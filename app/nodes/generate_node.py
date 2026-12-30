from app.integrations.llm.gemini_client import complete
from app.prompts.generation_prompt import GENERATION_SYSTEM_PROMPT, GENERATION_USER_PROMPT
from app.state.chat_state import ChatState


def generate_node(state: ChatState) -> ChatState:
    context_items = state.get("reranked_context") or state["context"]
    user_prompt = GENERATION_USER_PROMPT.format(
        context="\n\n".join(context_items),
        sources="\n".join(state["sources"]),
        question=state["question"],
    )
    state["response"] = complete(user_prompt, system=GENERATION_SYSTEM_PROMPT, temperature=0.2)
    return state
