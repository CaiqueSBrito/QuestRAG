from app.state.chat_state import ChatState
from app.repositories.vector_repository import get_document_from_vectorstore
from app.utils.organizer_retrieve import organizer_retrieve

DEFAULT_MAX_ATTEMPTS = 3

def _get_excluded_chunk_ids(state: ChatState) -> list[str]:
    excluded_context = state.get("context_excluded") or []
    return [
        item["chunk_id"]
        for item in excluded_context
        if item.get("chunk_id")
    ]


def retrieve_node(state: ChatState) -> ChatState:
    """This node retrieve the documents from the vectorstore and organize them."""
    question = state["question"]
    state["retrieval_attempts"] = (state.get("retrieval_attempts") or 0) + 1
    state["max_attempts"] = state.get("max_attempts") or DEFAULT_MAX_ATTEMPTS

    excluded_chunk_ids = _get_excluded_chunk_ids(state)
    metadata_filter = None

    if excluded_chunk_ids:
        metadata_filter = {"chunk_id": {"$nin": excluded_chunk_ids}}

    docs_retrieved = get_document_from_vectorstore(
        query=question,
        metadata_filter=metadata_filter,
    )
    organized_docs = organizer_retrieve(docs_retrieved)

    state["context"] = organized_docs["context"]
    state["sources"] = organized_docs["sources"]
    state["chunk_id"] = organized_docs["chunk_id"]
    state["retrieval_score"] = organized_docs["retrieval_score"]

    return state 
