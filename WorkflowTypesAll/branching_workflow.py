"""
Branching/Router Workflow using LangGraph
This demonstrates conditional routing where the flow branches based on state conditions.
"""

from typing import TypedDict, Literal
from langgraph.graph import StateGraph, END


class BranchingState(TypedDict):
    """State for branching workflow."""
    input_number: int
    category: str
    processing_path: str
    result: str
    

def categorize(state: BranchingState) -> BranchingState:
    """Initial node that categorizes the input."""
    print("📍 Categorizing input...")
    num = state["input_number"]

    if num < 0:
        state["category"] = "negative"
    elif num == 0:
        state["category"] = "zero"
    elif num > 0 and num <= 10:
        state["category"] = "small_positive"
    else:
        state["category"] = "large_positive"

    print(f"   Category: {state['category']}")
    return state


def route_decision(state: BranchingState) -> Literal["process_negative", "process_zero", "process_small", "process_large"]:
    """Router function that decides which path to take."""
    print(f"🔀 Routing to path based on category: {state['category']}")

    category = state["category"]
    if category == "negative":
        return "process_negative"
    elif category == "zero":
        return "process_zero"
    elif category == "small_positive":
        return "process_small"
    else:
        return "process_large"


def process_negative(state: BranchingState) -> BranchingState:
    """Process negative numbers."""
    print("📍 Processing negative number...")
    state["processing_path"] = "negative_path"
    state["result"] = f"Negative number {state['input_number']} converted to positive: {abs(state['input_number'])}"
    print(f"   {state['result']}")
    return state


def process_zero(state: BranchingState) -> BranchingState:
    """Process zero."""
    print("📍 Processing zero...")
    state["processing_path"] = "zero_path"
    state["result"] = "Zero is neither positive nor negative - it's neutral!"
    print(f"   {state['result']}")
    return state


def process_small(state: BranchingState) -> BranchingState:
    """Process small positive numbers."""
    print("📍 Processing small positive number...")
    state["processing_path"] = "small_positive_path"
    state["result"] = f"Small number {state['input_number']} squared: {state['input_number'] ** 2}"
    print(f"   {state['result']}")
    return state


def process_large(state: BranchingState) -> BranchingState:
    """Process large positive numbers."""
    print("📍 Processing large positive number...")
    state["processing_path"] = "large_positive_path"
    state["result"] = f"Large number {state['input_number']} halved: {state['input_number'] / 2}"
    print(f"   {state['result']}")
    return state


def summarize(state: BranchingState) -> BranchingState:
    """Final node that summarizes the result."""
    print("📍 Summarizing results...")
    state["result"] = f"[{state['processing_path'].upper()}] {state['result']}"
    print(f"   Final: {state['result']}")
    return state


def create_branching_workflow():
    """Create and return a branching workflow graph."""
    workflow = StateGraph(BranchingState)

    # Add nodes
    workflow.add_node("categorize", categorize)
    workflow.add_node("process_negative", process_negative)
    workflow.add_node("process_zero", process_zero)
    workflow.add_node("process_small", process_small)
    workflow.add_node("process_large", process_large)
    workflow.add_node("summarize", summarize)

    # Set entry point
    workflow.set_entry_point("categorize")

    # Add conditional edges (branching logic)
    workflow.add_conditional_edges(
        "categorize",
        route_decision,
        {
            "process_negative": "process_negative",
            "process_zero": "process_zero",
            "process_small": "process_small",
            "process_large": "process_large"
        }
    )

    # All branches converge to summarize
    workflow.add_edge("process_negative", "summarize")
    workflow.add_edge("process_zero", "summarize")
    workflow.add_edge("process_small", "summarize")
    workflow.add_edge("process_large", "summarize")
    workflow.add_edge("summarize", END)

    return workflow.compile()


def run_branching_workflow(input_number: int):
    """Run the branching workflow with given input."""
    print("\n" + "="*60)
    print("🔀 BRANCHING/ROUTER WORKFLOW")
    print("="*60)
    print(f"Input Number: {input_number}\n")

    app = create_branching_workflow()

    initial_state = {
        "input_number": input_number,
        "category": "",
        "processing_path": "",
        "result": ""
    }

    result = app.invoke(initial_state)

    print("\n" + "-"*60)
    print(f"✅ Workflow Complete!")
    print(f"Path Taken: {result['processing_path']}")
    print(f"Final Output: {result['result']}")
    print("="*60 + "\n")

    return result


if __name__ == "__main__":
    # Example usage - test different branches
    print("Testing different branches:\n")
    run_branching_workflow(-5)    # negative path
    run_branching_workflow(0)     # zero path
    run_branching_workflow(7)     # small positive path
    run_branching_workflow(100)   # large positive path
