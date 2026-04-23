from app.state.chat_state import ChatState
from app.repositories.vector_repository import get_document_from_vectorstore
from app.schemas.chat_schema import ChatMessage, ChatResponse
from langchain_core.documents import Document
from app.rag.chunks.semantic_chunk import semantic_chunker
from app.repositories.vector_repository import get_vector_store, get_document_from_vectorstore
from app.services.ingest_service import ingest_service
from app.repositories.vector_repository import get_document_from_vectorstore

def retrieve_node(question: str, state: ChatState) -> ChatResponse:
    chunks = semantic_chunker(question)
    embedding = get_document_from_vectorstore(question)
    vector_store = get_vector_store(document=embedding, collection=get_chroma_collection())

    raw_results = vector_store.similarity_search_with_relevance_scores(question, k=20, score_threshold=0.7)

    filtered_results = []
    state["context"] = filtered_results
    