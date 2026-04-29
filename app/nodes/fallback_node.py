from app.state.chat_state import ChatState


def _get_item(items: list, index: int, default=None):
    return items[index] if index < len(items) else default


def _build_excluded_context(state: ChatState) -> list[dict]:
    scored_context = state.get("scored_context") or []
    if scored_context:
        return [
            {"attempt": state.get("retrieval_attempts", 0), **item} for item in scored_context
        ]

    context = state.get("context") or []
    sources = state.get("sources") or []
    chunk_ids = state.get("chunk_id") or []
    retrieval_scores = state.get("retrieval_score") or []

    return [
        {
            "attempt": state.get("retrieval_attempts", 0),
            "context": passage,
            "source": _get_item(sources, index, "unknown"),
            "chunk_id": _get_item(chunk_ids, index, ""),
            "retrieval_score": _get_item(retrieval_scores, index),
            "rerank_score": None,
        }
        for index, passage in enumerate(context)
    ]


def fallback_node(state: ChatState) -> ChatState:
    """Stores rejected context and resets transient retrieval data."""
    question = state.get("question", "")
    excluded_context = state.get("context_excluded") or []
    rejected_context = _build_excluded_context(state)
    last_validation = {
        "valid_context": state.get("valid_context"),
        "validation_confidence": state.get("validation_confidence"),
        "validation_reason": state.get("validation_reason"),
        "validation_answerability": state.get("validation_answerability"),
        "validation_evidence": state.get("validation_evidence") or [],
    }
    excluded_context.extend(rejected_context)

    state["context_excluded"] = excluded_context
    state["context"] = []
    state["sources"] = []
    state["chunk_id"] = []
    state["retrieval_score"] = []
    state["scored_context"] = []
    state["reranked_context"] = []
    state["reranked_score"] = []
    state["valid_context"] = None
    state["validation_confidence"] = None
    state["validation_reason"] = None
    state["validation_answerability"] = None
    state["validation_evidence"] = []

    max_attempts = state.get("max_attempts") or 3
    retrieval_attempts = state.get("retrieval_attempts") or 0

    if retrieval_attempts < max_attempts:
        state["response"] = ""
        return state

    best_context = state.get("context_excluded") or []
    state["context"] = [item["context"] for item in best_context[:5] if item.get("context")]
    state["sources"] = [item["source"] for item in best_context[:5] if item.get("source")]
    state["chunk_id"] = [item["chunk_id"] for item in best_context[:5] if item.get("chunk_id")]
    state["retrieval_score"] = [
        item["retrieval_score"]
        for item in best_context[:5]
        if item.get("retrieval_score") is not None
    ]
    state["valid_context"] = last_validation["valid_context"]
    state["validation_confidence"] = last_validation["validation_confidence"]
    state["validation_reason"] = last_validation["validation_reason"]
    state["validation_answerability"] = last_validation["validation_answerability"]
    state["validation_evidence"] = last_validation["validation_evidence"]
    state["response"] = (
        "O contexto recuperado nao contem informacoes suficientes para criar "
        "um caderno de questoes confiavel sobre esse pedido.\n\n"
        f"Pedido recebido: {question}"
    )

    return state
