from app.state.chat_state import ChatState
from langchain_google_genai import ChatGoogleGenerativeAI

def validate_context_node(state: ChatState) -> ChatState:
    """Validates if the retrieved context is relevant to the question."""
    question = state["question"]
    context = state["context"]

    validation_prompt = f"""You are given a question and a context.

Question: {question}
Context: {context}

Is the context relevant to the question? Answer with 'yes' or 'no'.
If relevant, also extract the exact text from the context that answers the question.
If not relevant, just say 'no'."""
    
    llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash")  
    response = llm.invoke(validation_prompt)
    response_text = response.content.lower()

    if "yes" in response_text or "sim" in response_text:
        state["valid_context"] = True
    else:
        state["valid_context"] = False

    return state
