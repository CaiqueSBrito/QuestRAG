from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    question: str = Field(..., min_length=1, description="Pergunta do usuario")
    max_attempts: int = Field(default=3, ge=1, le=10, description="Numero maximo de tentativas de recuperacao")


class ChatResponse(BaseModel):
    question: str = Field(..., description="Pergunta feita")
    response: str = Field(..., description="Resposta gerada")
    context: list[str] = Field(default_factory=list, description="Contextos usados na resposta")
    sources: list[str] = Field(default_factory=list, description="Fontes recuperadas")
    chunk_id: list[str] = Field(default_factory=list, description="IDs dos chunks recuperados")
    retrieval_attempts: int = Field(default=0, description="Numero de tentativas de recuperacao")
    max_attempts: int = Field(default=3, description="Numero maximo de tentativas")
    retrieval_score: list[float] | None = Field(default=None, description="Scores da busca vetorial")
    reranked_score: list[float] | None = Field(default=None, description="Scores do reranker")
    valid_context: bool | None = Field(default=None, description="Indica se o contexto foi validado")
    validation_confidence: float | None = Field(default=None, description="Confianca da validacao do contexto")
    validation_reason: str | None = Field(default=None, description="Justificativa da validacao do contexto")
    validation_answerability: str | None = Field(default=None, description="Classificacao de suficiência do contexto")
    validation_evidence: list[str] | None = Field(default=None, description="Evidencias usadas na validacao")
