from app.state.chat_state import ChatState
from app.services.rerank_service import score_query_passage_pairs

MIN_RERANK_SCORE = 0.0
MAX_RERANKED_CONTEXTS = 8
FALLBACK_TOP_CONTEXTS = 5


def rerank_node(state: ChatState) -> ChatState:
    """Scores retrieved context passages for reranking."""
    question = state["question"]
    context = state["context"]
    sources = state.get("sources") or []
    chunk_ids = state.get("chunk_id") or []
    retrieval_scores = state.get("retrieval_score") or []
    if not context:
        state["response"] = "Context not retrieved"
        state["scored_context"] = []
        state["reranked_context"] = []
        state["reranked_score"] = []
        return state

    scores = score_query_passage_pairs(question, context)
    scored_passages = sorted(
        [
            {
                "context": passage,
                "source": sources[index] if index < len(sources) else "unknown",
                "chunk_id": chunk_ids[index] if index < len(chunk_ids) else "",
                "retrieval_score": retrieval_scores[index] if index < len(retrieval_scores) else None,
                "rerank_score": scores[index] if index < len(scores) else None,
            }
            for index, passage in enumerate(context)
        ],
        key=lambda item: item["rerank_score"] if item["rerank_score"] is not None else float("-inf"),
        reverse=True,
    )
    state["scored_context"] = scored_passages

    filtered_passages = [
        item
        for item in scored_passages
        if item["rerank_score"] is not None and item["rerank_score"] >= MIN_RERANK_SCORE
    ][:MAX_RERANKED_CONTEXTS]

    if not filtered_passages:
        filtered_passages = scored_passages[:FALLBACK_TOP_CONTEXTS]

    state["reranked_context"] = [item["context"] for item in filtered_passages]
    state["reranked_score"] = [item["rerank_score"] for item in filtered_passages]
    state["sources"] = [item["source"] for item in filtered_passages]
    state["chunk_id"] = [item["chunk_id"] for item in filtered_passages]
    state["retrieval_score"] = [item["retrieval_score"] for item in filtered_passages]
    return state
