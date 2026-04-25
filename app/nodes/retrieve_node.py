from app.state.chat_state import ChatState
from app.repositories.vector_repository import get_document_from_vectorstore
from app.schemas.chat_schema import ChatMessage, ChatResponse
from app.repositories.vector_repository import get_vector_store, get_document_from_vectorstore

def retrieve_node(question: str, state: ChatState) -> ChatResponse:

    docs_retrieved = get_document_from_vectorstore(question)

    state["context"] = docs_retrieved
    
    