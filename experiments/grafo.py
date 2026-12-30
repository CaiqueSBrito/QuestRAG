from app.state.agent_state import AgentState

from langgraph.graph import END, START, StateGraph

def guess_node(state: AgentState) -> AgentState:
    state["guess"] = random.choice(state["choices"])
    state["guesses"].append(state["guess"])
    state["attemps"] += 1
    return state

def check_guess(state: AgentState) -> AgentState:
    if state["number"] in state["guesses"] and state["attemps"] < 7:
        return "win"
    state["upper_bound"] = state["upper_bound"] - 1
    state["lower_bound"] = state["lower_bound"] + 1
    state["choices"].pop(state["upper_bound"])
    state["choices"].pop(state["lower_bound"])
    state["choices"].remove(state["guess"])
    return "continue"

graph = StateGraph(AgentState)

graph.add_node("guess", guess_node)
graph.add_node("check", check_guess)

graph.add_edge(START, "guess")
graph.add_conditional_edges("guess", check_guess, {"win": END, "continue": "guess"})

app = graph.compile()

entrada = {"name": "Caique", "number": 15, "guesses": [], "attemps": 0, "upper_bound": 19, "lower_bound": 0, "choices": [1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19,20]}
resultado = app.invoke(entrada)

print(resultado)
