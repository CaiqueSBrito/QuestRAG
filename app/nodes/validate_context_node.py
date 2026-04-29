import json
import re
import unicodedata
from typing import Literal

from langchain_google_genai import ChatGoogleGenerativeAI
from pydantic import BaseModel, Field, ValidationError

from app.core.settings import settings
from app.state.chat_state import ChatState

MIN_SUFFICIENT_CONFIDENCE = 0.65
MIN_PARTIAL_CONFIDENCE = 0.45
MAX_CONTEXT_CHARS = 12000
MIN_LOCAL_RETRIEVAL_SCORE = 0.45
MAX_EVIDENCE_ITEMS = 3

STOPWORDS = {
    "a",
    "ao",
    "aos",
    "as",
    "com",
    "cria",
    "criar",
    "crie",
    "de",
    "do",
    "dos",
    "e",
    "elabore",
    "em",
    "gere",
    "monte",
    "o",
    "os",
    "para",
    "questao",
    "questoes",
    "simulado",
    "simulados",
    "sobre",
    "um",
    "uma",
}

QUESTION_GENERATION_TERMS = {
    "caderno",
    "criar",
    "crie",
    "elabore",
    "gerar",
    "gere",
    "monte",
    "questao",
    "questoes",
    "simulado",
    "simulados",
}


class ContextValidation(BaseModel):
    answerability: Literal["sufficient", "partial", "insufficient"] = Field(
        description="Whether the context can answer the request reliably."
    )
    confidence: float = Field(ge=0.0, le=1.0)
    reason: str
    evidence: list[str] = Field(default_factory=list)


def _format_context(context: list[str]) -> str:
    formatted_items = []
    remaining_chars = MAX_CONTEXT_CHARS

    for index, passage in enumerate(context, start=1):
        if remaining_chars <= 0:
            break

        passage_text = passage.strip()
        if not passage_text:
            continue

        passage_text = passage_text[:remaining_chars]
        formatted_items.append(f"<passage id=\"{index}\">\n{passage_text}\n</passage>")
        remaining_chars -= len(passage_text)

    return "\n\n".join(formatted_items)


def _normalize_text(text: str) -> str:
    normalized = unicodedata.normalize("NFKD", text.lower())
    return "".join(char for char in normalized if not unicodedata.combining(char))


def _token_roots(text: str) -> set[str]:
    tokens = re.findall(r"[a-z0-9]+", _normalize_text(text))
    roots = set()

    for token in tokens:
        if len(token) <= 2 or token in STOPWORDS:
            continue

        roots.add(token)
        if len(token) > 4 and token.endswith("s"):
            roots.add(token[:-1])

    return roots


def _is_question_generation_request(question: str) -> bool:
    question_terms = _token_roots(question)
    return bool(question_terms & QUESTION_GENERATION_TERMS)


def _build_evidence(question_terms: set[str], context: list[str]) -> list[str]:
    evidence = []

    for passage in context:
        passage_terms = _token_roots(passage)
        if not question_terms.intersection(passage_terms):
            continue

        passage_text = " ".join(passage.split())
        evidence.append(passage_text[:280])

        if len(evidence) >= MAX_EVIDENCE_ITEMS:
            break

    return evidence


def _build_local_validation(question: str, context: list[str], retrieval_scores: list[float] | None) -> ContextValidation:
    question_terms = _token_roots(question)
    evidence = _build_evidence(question_terms, context)
    max_retrieval_score = max(retrieval_scores or [0.0])
    is_generation_request = _is_question_generation_request(question)

    if not evidence:
        return ContextValidation(
            answerability="insufficient",
            confidence=0.0,
            reason="Nao houve intersecao tematica clara entre a pergunta e o contexto recuperado.",
            evidence=[],
        )

    if is_generation_request and max_retrieval_score >= MIN_LOCAL_RETRIEVAL_SCORE:
        return ContextValidation(
            answerability="sufficient",
            confidence=max(0.72, min(0.9, max_retrieval_score + 0.2)),
            reason=(
                "O pedido e de criacao de questoes e o contexto recuperado contem "
                "fatos diretamente relacionados ao tema solicitado."
            ),
            evidence=evidence,
        )

    return ContextValidation(
        answerability="partial",
        confidence=max(0.5, min(0.75, max_retrieval_score + 0.1)),
        reason="O contexto recuperado contem trechos relacionados ao tema solicitado.",
        evidence=evidence,
    )


def _is_accepted(validation: ContextValidation) -> bool:
    sufficient_context = (
        validation.answerability == "sufficient"
        and validation.confidence >= MIN_SUFFICIENT_CONFIDENCE
        and bool(validation.evidence)
    )
    partial_but_usable_context = (
        validation.answerability == "partial"
        and validation.confidence >= MIN_PARTIAL_CONFIDENCE
        and bool(validation.evidence)
    )
    return sufficient_context or partial_but_usable_context


def _select_validation_result(llm_validation: ContextValidation, local_validation: ContextValidation) -> ContextValidation:
    if _is_accepted(llm_validation):
        return llm_validation

    if _is_accepted(local_validation):
        return local_validation

    return llm_validation


def _build_validation_prompt(question: str, context: list[str]) -> str:
    formatted_context = _format_context(context)
    return f"""
<task>
Avalie se o contexto recuperado oferece base factual para executar o pedido do usuario de forma confiavel.
</task>

<question>
{question}
</question>

<context>
{formatted_context}
</context>

<rules>
- Responda apenas com JSON valido, sem Markdown.
- Para pedidos de criacao de questoes, simulados ou cadernos, o contexto nao precisa responder uma pergunta unica; ele precisa conter fatos, conceitos ou curiosidades suficientes para criar itens avaliativos sobre o tema.
- Marque "sufficient" se o contexto trouxer informacoes diretamente relacionadas ao tema e permitir criar uma resposta util.
- Marque "partial" se houver informacao relacionada e utilizavel, mesmo que falte base para uma resposta ampla.
- Marque "insufficient" se o contexto for irrelevante, vazio, generico demais ou nao sustentar a resposta.
- Nao considere conhecimento externo. Avalie apenas o contexto fornecido.
- Em "evidence", copie trechos curtos que justifiquem a decisao.
</rules>

<json_schema>
{{
  "answerability": "sufficient | partial | insufficient",
  "confidence": 0.0,
  "reason": "explicacao curta",
  "evidence": ["trecho relevante 1", "trecho relevante 2"]
}}
</json_schema>
""".strip()


def _parse_validation_response(content: str) -> ContextValidation:
    cleaned_content = content.strip()

    if cleaned_content.startswith("```"):
        cleaned_content = cleaned_content.removeprefix("```json").removeprefix("```").strip()
        cleaned_content = cleaned_content.removesuffix("```").strip()

    try:
        return ContextValidation.model_validate_json(cleaned_content)
    except ValidationError:
        data = json.loads(cleaned_content)
        return ContextValidation.model_validate(data)


def _apply_validation_result(state: ChatState, validation: ContextValidation) -> ChatState:
    state["validation_confidence"] = validation.confidence
    state["validation_reason"] = validation.reason
    state["validation_answerability"] = validation.answerability
    state["validation_evidence"] = validation.evidence
    state["valid_context"] = _is_accepted(validation)
    return state


def validate_context_node(state: ChatState) -> ChatState:
    """Validate whether retrieved context can support a reliable answer."""
    question = state["question"]
    context = state.get("context") or []

    if not context:
        state["valid_context"] = False
        state["validation_confidence"] = 0.0
        state["validation_reason"] = "Nenhum contexto foi recuperado."
        state["validation_answerability"] = "insufficient"
        state["validation_evidence"] = []
        return state

    local_validation = _build_local_validation(
        question=question,
        context=context,
        retrieval_scores=state.get("retrieval_score") or [],
    )
    prompt = _build_validation_prompt(question, context)
    llm = ChatGoogleGenerativeAI(
        model="gemini-2.5-flash",
        api_key=settings.GEMINI_API_KEY,
        temperature=0,
    )

    try:
        response = llm.invoke(prompt)
        llm_validation = _parse_validation_response(response.content)
        validation = _select_validation_result(llm_validation, local_validation)
    except Exception as exc:
        if _is_accepted(local_validation):
            validation = local_validation
        else:
            validation = ContextValidation(
                answerability="insufficient",
                confidence=0.0,
                reason=f"Falha ao validar contexto de forma estruturada: {exc}",
                evidence=[],
            )

    return _apply_validation_result(state, validation)
