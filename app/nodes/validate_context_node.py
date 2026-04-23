from langchain_core.documents import Document
from app.state.chat_state import ChatState

def validate_context_node(state: ChatState) -> ChatState:
    """Validates if the retrieved context is relevant to the question."""
    question = state["question"]
    context = state["context"]

    # Build the prompt for the LLM to validate the context
    validation_prompt = f"""You are given a question and a context.

Question: {question}
Context: {context}

Is the context relevant to the question? Answer with 'yes' or 'no'.
If relevant, also extract the exact text from the context that answers the question.
If not relevant, just say 'no'."""
    
    # Use the LLM to validate the context
    llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash")  # Using Gemini 2.5 Flash for better reasoning
    response = llm.invoke(validation_prompt)
    response_text = response.content.lower()

    # Check if the response contains 'yes' (indicating relevance)
    if "yes" in response_text or "sim" in response_text:
        # Extract the relevant text if provided in the response
        # We'll try to find text after "Relevant text:" or just take the whole response if it seems relevant
        if "relevant text:" in response_text:
            relevant_text = response_text.split("relevant text:")[-1].strip()
        else:
            relevant_text = context  # Fallback to the whole context if no specific text is extracted
        
        # Update the state with the relevant context
        state["context"] = [relevant_text]  # Keep it as a list for consistency
        state["response"] = response.content  # Store the LLM's response
        state["validation_status"] = "relevant"  # Add a status field
    else:
        # Context is not relevant
        state["context"] = []  # Clear the context
        state["response"] = response.content  # Store the LLM's response
        state["validation_status"] = "not_relevant"  # Add a status field
    
    return state