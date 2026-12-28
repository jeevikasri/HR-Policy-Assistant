from rag import answer

from typing import TypedDict
from langgraph.graph import StateGraph, START, END


class State(TypedDict):
    question: str
    kind: str
    reply: str
    approved: bool

ACTION_STARTS = ("apply", "book", "request", "submit", "raise", "create")
POLITE_STARTS = ("please ", "can you ", "could you ", "kindly ")


def classify(state: State):
    q = state["question"].lower().strip()
    for p in POLITE_STARTS:
        if q.startswith(p):
            q = q[len(p):]
    if q.startswith(ACTION_STARTS):
        return {"kind": "action"}
    return {"kind": "policy"}

def policy_node(state: State):
    return {"reply": answer(state["question"])}

def action_node(state: State):
    return {"reply": "Proposed action: " + state["question"]}


def approval_node(state: State):
    print("Proposed action:", state["question"])
    choice = input("Approve? (yes/no): ").strip().lower()
    return {"approved": choice == "yes"}


def after_approval(state: State):
    return "run" if state["approved"] else "cancel"


def run_tool(state: State):
    print("run_tool reached")
    return {"reply": "Done (simulated): " + state["question"]}


def cancel_node(state: State):
    return {"reply": "Cancelled. No action was taken."}

def route(state: State):
    return state["kind"]

builder = StateGraph(State)

builder.add_node("classify", classify)
builder.add_node("policy", policy_node)
builder.add_node("action", action_node)
builder.add_node("approval", approval_node)
builder.add_node("run_tool", run_tool)
builder.add_node("cancel", cancel_node)

builder.add_edge(START, "classify")
builder.add_conditional_edges("classify", route, {"policy": "policy", "action": "action"})
builder.add_edge("policy", END)
builder.add_edge("action", "approval")
builder.add_conditional_edges("approval", after_approval, {"run": "run_tool", "cancel": "cancel"})
builder.add_edge("run_tool", END)
builder.add_edge("cancel", END)

graph = builder.compile()

result = graph.invoke({"question": "Apply leave for me tomorrow"})
print("FINAL REPLY:", result["reply"])

from IPython.display import Image, display

display(Image(graph.get_graph().draw_mermaid_png()))