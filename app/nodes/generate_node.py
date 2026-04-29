from app.state.chat_state import ChatState
from app.schemas.chat_schema import ChatResponse
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import SystemMessage, HumanMessage
from app.prompts.generation_prompt import GENERATION_SYSTEM_PROMPT, GENERATION_USER_PROMPT


def generate_node(state: ChatState) -> dict:
    """This node generates the response to the question."""
    
    question = state["question"]
    context_items = state.get("reranked_context") or state["context"]
    context = "\n\n".join(context_items)
    sources = "\n".join(state["sources"])

    user_prompt = GENERATION_USER_PROMPT.format(
        context=context,
        sources=sources,
        question=question,
    )

    messages = [
        SystemMessage(content=GENERATION_SYSTEM_PROMPT),
        HumanMessage(content=user_prompt),
    ]

    llm = ChatGoogleGenerativeAI(model="gemini-2.0-flash")
    response = llm.invoke(messages)

    state["response"] = response.content
    return state
