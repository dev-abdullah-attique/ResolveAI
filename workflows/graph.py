from typing import TypedDict, Any
from langgraph.graph import StateGraph, START, END
from agents.classifier import classify
from agents.analyzer import analyze
from agents.verifier import verify
from agents.action_planner import build_action_plan

class ResolveState(TypedDict, total=False):
    document_text: str
    provider: str
    model: str
    classification: dict
    analysis: dict
    verification: dict
    action_plan: dict
    error: str

def classify_node(state):
    return {
        "classification": classify(
            state["document_text"], state["provider"], state.get("model")
        )
    }

def analyze_node(state):
    return {
        "analysis": analyze(
            state["document_text"], state["provider"], state.get("model")
        )
    }

def verify_node(state):
    revised, verification = verify(
        state["document_text"], state["analysis"], state["provider"],
        state.get("model"),
    )
    return {"analysis": revised, "verification": verification}

def action_node(state):
    return {
        "action_plan": build_action_plan(
            state["analysis"], state["provider"], state.get("model")
        )
    }

builder = StateGraph(ResolveState)
builder.add_node("classify", classify_node)
builder.add_node("analyze", analyze_node)
builder.add_node("verify", verify_node)
builder.add_node("action_plan", action_node)
builder.add_edge(START, "classify")
builder.add_edge("classify", "analyze")
builder.add_edge("analyze", "verify")
builder.add_edge("verify", "action_plan")
builder.add_edge("action_plan", END)
resolve_graph = builder.compile()

def run_analysis(text, filename, provider, model=None):
    result = resolve_graph.invoke({
        "document_text": text,
        "provider": provider,
        "model": model,
    })
    result["summary"] = result.get("analysis", {}).get("summary", {})
    result["key_details"] = result.get("analysis", {}).get("key_details", {})
    result["clauses"] = result.get("analysis", {}).get("clauses", [])
    result["obligations"] = result.get("analysis", {}).get("obligations", [])
    result["deadlines"] = result.get("analysis", {}).get("deadlines", [])
    result["risks"] = result.get("analysis", {}).get("risks", [])
    result["action_checklist"] = result.get("action_plan", {}).get("checklist",
                                      result.get("analysis", {}).get("action_checklist", []))
    # Do not return or persist the original uploaded document text or provider credentials.
    result.pop("document_text", None)
    result.pop("provider", None)
    result.pop("model", None)
    return result
