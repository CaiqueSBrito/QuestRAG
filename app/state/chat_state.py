from typing import Any, List, TypedDict

class ChatState(TypedDict):
    question: str 
    tenant_id: str
    context: List[str] #receber no retrieval
    reranked_context: List[str] | None #receber no rerank
    scored_context: List[dict[str, Any]] | None #contexto com score do rerank
    context_excluded: List[dict[str, Any]] | None
    sources: List[str] #receber no retrieval
    retrieval_attempts: int #receber no retrieval
    retrieval_score: List[float] | None #receber no retrieval
    reranked_score: List[float] | None #receber no rerank
    max_attempts: int | None #definido no validate
    valid_context: bool | None #definido no validate
    validation_confidence: float | None
    validation_reason: str | None
    validation_answerability: str | None
    validation_evidence: List[str] | None
    response: str #receber no generate
    chunk_id: List[str] | None #receber no retrieval
