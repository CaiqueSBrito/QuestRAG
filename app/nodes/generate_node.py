from app.state.chat_state import ChatState
from app.schemas.chat_schema import ChatResponse
from langchain_google_genai import ChatGoogleGenerativeAI

def generate_node(state: ChatState) -> ChatResponse:
    state["question"]
    state["context"]
    state["sources"]

    llm = ChatGoogleGenerativeAI