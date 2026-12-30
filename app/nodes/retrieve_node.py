from app.state.chat_state import ChatState
from app.repositories.vector_repository import get_document_from_vectorstore
from app.utils.organizer_retrieve import organizer_retrieve

DEFAULT_MAX_ATTEMPTS = 3


def _get_excluded_chunk_ids(state: ChatState) -> list[str]:
    return [item["chunk_id"] for item in (state.get("context_excluded") or []) if item.get("chunk_id")]


def retrieve_node(state: ChatState) -> ChatState:
    state["retrieval_attempts"] = (state.get("retrieval_attempts") or 0) + 1
    state["max_attempts"] = state.get("max_attempts") or DEFAULT_MAX_ATTEMPTS
    excluded_chunk_ids = _get_excluded_chunk_ids(state)
    metadata_filter = {"chunk_id": {"$nin": excluded_chunk_ids}} if excluded_chunk_ids else None
    docs = get_document_from_vectorstore(state["question"], metadata_filter, tenant=state["tenant_id"])
    organized = organizer_retrieve(docs)
    state["context"] = organized["context"]
    state["sources"] = organized["sources"]
    state["chunk_id"] = organized["chunk_id"]
    state["retrieval_score"] = organized["retrieval_score"]
    return state
