"""
ConditionalEdge / RouterEdge - Dynamic routing based on state
Demonstrates: Complex routing logic, decision trees, multi-path workflows
"""

from typing import TypedDict, Literal
from langgraph.graph import StateGraph, END

# Define state
class RouterState(TypedDict):
    input_type: str
    data: str
    priority: str
    result: str
    route_history: list[str]

# Node functions
def classify_input(state: RouterState) -> RouterState:
    """Classify the input type"""
    data = state["data"].lower()

    if "urgent" in data or "critical" in data:
        input_type = "urgent"
        priority = "high"
    elif "question" in data or "?" in data:
        input_type = "query"
        priority = "medium"
    elif "feedback" in data or "complaint" in data:
        input_type = "feedback"
        priority = "medium"
    else:
        input_type = "general"
        priority = "low"

    print(f"📋 Classified as: {input_type} (Priority: {priority})")

    return {
        **state,
        "input_type": input_type,
        "priority": priority,
        "route_history": state.get("route_history", []) + ["classify"]
    }

def handle_urgent(state: RouterState) -> RouterState:
    """Handle urgent requests"""
    print("🚨 URGENT: Immediate attention required!")
    return {
        **state,
        "result": f"URGENT handled: {state['data'][:50]}...",
        "route_history": state["route_history"] + ["urgent_handler"]
    }

def handle_query(state: RouterState) -> RouterState:
    """Handle query requests"""
    print("❓ QUERY: Processing question...")
    return {
        **state,
        "result": f"Query answered: {state['data'][:50]}...",
        "route_history": state["route_history"] + ["query_handler"]
    }

def handle_feedback(state: RouterState) -> RouterState:
    """Handle feedback"""
    print("💬 FEEDBACK: Recording user feedback...")
    return {
        **state,
        "result": f"Feedback recorded: {state['data'][:50]}...",
        "route_history": state["route_history"] + ["feedback_handler"]
    }

def handle_general(state: RouterState) -> RouterState:
    """Handle general requests"""
    print("📝 GENERAL: Standard processing...")
    return {
        **state,
        "result": f"General request processed: {state['data'][:50]}...",
        "route_history": state["route_history"] + ["general_handler"]
    }

def quality_check(state: RouterState) -> RouterState:
    """Perform quality check"""
    print("✅ Quality check passed")
    return {
        **state,
        "route_history": state["route_history"] + ["quality_check"]
    }

def escalate(state: RouterState) -> RouterState:
    """Escalate to human"""
    print("⬆️  Escalating to human operator...")
    return {
        **state,
        "result": state["result"] + " [ESCALATED]",
        "route_history": state["route_history"] + ["escalate"]
    }

def finalize(state: RouterState) -> RouterState:
    """Finalize processing"""
    print("🏁 Finalizing...")
    return {
        **state,
        "result": state["result"] + " ✓",
        "route_history": state["route_history"] + ["finalize"]
    }

# Routing functions
def route_by_type(state: RouterState) -> Literal["urgent", "query", "feedback", "general"]:
    """Route based on input type"""
    return state["input_type"]

def route_by_priority(state: RouterState) -> Literal["escalate", "quality_check"]:
    """Route based on priority"""
    if state["priority"] == "high":
        return "escalate"
    return "quality_check"

# Build the graph
def create_conditional_edge_graph() -> StateGraph:
    """Create graph with complex conditional routing"""
    workflow = StateGraph(RouterState)

    # Add nodes
    workflow.add_node("classify", classify_input)
    workflow.add_node("urgent_handler", handle_urgent)
    workflow.add_node("query_handler", handle_query)
    workflow.add_node("feedback_handler", handle_feedback)
    workflow.add_node("general_handler", handle_general)
    workflow.add_node("quality_check", quality_check)
    workflow.add_node("escalate", escalate)
    workflow.add_node("finalize", finalize)

    # Set entry point
    workflow.set_entry_point("classify")

    # First level routing: by type
    workflow.add_conditional_edges(
        "classify",
        route_by_type,
        {
            "urgent": "urgent_handler",
            "query": "query_handler",
            "feedback": "feedback_handler",
            "general": "general_handler"
        }
    )

    # Second level routing: by priority
    for handler in ["urgent_handler", "query_handler", "feedback_handler", "general_handler"]:
        workflow.add_conditional_edges(
            handler,
            route_by_priority,
            {
                "escalate": "escalate",
                "quality_check": "quality_check"
            }
        )

    # Final edges
    workflow.add_edge("escalate", "finalize")
    workflow.add_edge("quality_check", "finalize")
    workflow.add_edge("finalize", END)

    return workflow.compile()

# Example usage
if __name__ == "__main__":
    print("=" * 60)
    print("ConditionalEdge Example - Dynamic Routing")
    print("=" * 60)

    app = create_conditional_edge_graph()

    # Test different input types
    test_cases = [
        {"data": "URGENT: System is down!", "description": "Urgent issue"},
        {"data": "How do I reset my password?", "description": "User question"},
        {"data": "Feedback: The app is too slow", "description": "User feedback"},
        {"data": "Hello, I need some help", "description": "General request"}
    ]

    for i, test_case in enumerate(test_cases, 1):
        print(f"\n{'─' * 60}")
        print(f"Test Case {i}: {test_case['description']}")
        print(f"{'─' * 60}")

        initial_state: RouterState = {
            "input_type": "",
            "data": test_case["data"],
            "priority": "",
            "result": "",
            "route_history": []
        }

        final_state = app.invoke(initial_state)

        print(f"\n📊 Results:")
        print(f"  Result: {final_state['result']}")
        print(f"  Route: {' → '.join(final_state['route_history'])}")
