from langgraph.graph import START, END, StateGraph
from app.core.telemetry import traced_node
from app.state.chat_state import ChatState
from app.nodes.validate_context_node import validate_context_node
from app.nodes.retrieve_node import retrieve_node
from app.nodes.rerank_node import rerank_node
from app.nodes.generate_node import generate_node
from app.nodes.fallback_node import fallback_node


def route_after_validate(state: ChatState) -> str:
    if state.get("valid_context") is False:
        return "fallback"

    if not state.get("context"):
        return "fallback"

    return "rerank"


def route_after_rerank(state: ChatState) -> str:
    if not state.get("reranked_context"):
        return "fallback"

    return "generate"


def route_after_fallback(state: ChatState) -> str:
    retrieval_attempts = state.get("retrieval_attempts") or 0
    max_attempts = state.get("max_attempts") or 3

    if retrieval_attempts < max_attempts:
        return "retrieve"

    return "end"


workflow = StateGraph(ChatState)


workflow.add_node("validate", traced_node("validate", validate_context_node))
workflow.add_node("retrieve", traced_node("retrieve", retrieve_node))
workflow.add_node("rerank", traced_node("rerank", rerank_node))
workflow.add_node("generate", traced_node("generate", generate_node))
workflow.add_node("fallback", traced_node("fallback", fallback_node))

workflow.add_edge(START, "retrieve")
workflow.add_edge("retrieve", "validate")
workflow.add_conditional_edges("validate", route_after_validate, {"fallback": "fallback", "rerank": "rerank"})
workflow.add_conditional_edges("rerank", route_after_rerank, {"fallback": "fallback", "generate": "generate"})
workflow.add_conditional_edges("fallback", route_after_fallback, {"retrieve": "retrieve", "end": END})
workflow.add_edge("generate", END)

app = workflow.compile()
