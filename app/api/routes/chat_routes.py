import logging

from fastapi import APIRouter, Depends, HTTPException, status

from app.core.security import current_tenant
from app.core.telemetry import span
from app.graphs.rag_graph import app as rag_app
from app.schemas.chat_schema import ChatRequest, ChatResponse

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/chat", tags=["chat"])


@router.post("", response_model=ChatResponse, status_code=status.HTTP_200_OK)
def chat(request: ChatRequest, tenant: str = Depends(current_tenant)) -> ChatResponse:
    initial_state = {
        "question": request.question,
        "tenant_id": tenant,
        "context": [],
        "reranked_context": None,
        "scored_context": None,
        "context_excluded": [],
        "sources": [],
        "retrieval_attempts": 0,
        "retrieval_score": None,
        "reranked_score": None,
        "max_attempts": request.max_attempts,
        "valid_context": None,
        "validation_confidence": None,
        "validation_reason": None,
        "validation_answerability": None,
        "validation_evidence": None,
        "response": "",
        "chunk_id": None,
    }

    try:
        with span("rag.chat"):
            result = rag_app.invoke(initial_state)
    except Exception as exc:
        logger.error("RAG request failed: %s", type(exc).__name__)
        raise HTTPException(status.HTTP_500_INTERNAL_SERVER_ERROR, "Erro ao executar o grafo RAG.") from None

    return ChatResponse(
        question=result["question"],
        response=result.get("response", ""),
        context=result.get("reranked_context") or result.get("context") or [],
        sources=result.get("sources") or [],
        chunk_id=result.get("chunk_id") or [],
        retrieval_attempts=result.get("retrieval_attempts") or 0,
        max_attempts=result.get("max_attempts") or request.max_attempts,
        retrieval_score=result.get("retrieval_score"),
        reranked_score=result.get("reranked_score"),
        valid_context=result.get("valid_context"),
        validation_confidence=result.get("validation_confidence"),
        validation_reason=result.get("validation_reason"),
        validation_answerability=result.get("validation_answerability"),
        validation_evidence=result.get("validation_evidence"),
    )
