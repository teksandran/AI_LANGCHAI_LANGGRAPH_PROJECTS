"""
StateGraph - Basic stateful workflow with conditional routing
Demonstrates: Simple state management, conditional edges, basic workflow
"""

from typing import TypedDict, Literal
from langgraph.graph import StateGraph, END

# Define state structure
class WorkflowState(TypedDict):
    input: str
    counter: int
    result: str
    error: str | None

# Node functions
def initialize_node(state: WorkflowState) -> WorkflowState:
    """Initialize the workflow"""
    print(f"📥 Initializing with input: {state['input']}")
    return {
        **state,
        "counter": 0,
        "result": "",
        "error": None
    }

def process_node(state: WorkflowState) -> WorkflowState:
    """Process the input"""
    print(f"⚙️  Processing... (iteration {state['counter'] + 1})")
    counter = state["counter"] + 1
    result = state["result"] + f"Step {counter}: Processed '{state['input']}'. "

    return {
        **state,
        "counter": counter,
        "result": result
    }

def validate_node(state: WorkflowState) -> WorkflowState:
    """Validate the processing"""
    print(f"✅ Validating result...")

    # Simulate validation logic
    if state["counter"] >= 3:
        return {**state, "result": state["result"] + "Validation passed!"}
    else:
        return {**state, "error": "Need more iterations"}

def error_handler_node(state: WorkflowState) -> WorkflowState:
    """Handle errors"""
    print(f"⚠️  Handling error: {state['error']}")
    return {
        **state,
        "error": None  # Clear error to retry
    }

def finalize_node(state: WorkflowState) -> WorkflowState:
    """Finalize the workflow"""
    print(f"🏁 Finalizing workflow")
    return {
        **state,
        "result": state["result"] + "\n✨ Workflow completed successfully!"
    }

# Conditional routing functions
def should_continue_processing(state: WorkflowState) -> Literal["continue", "validate"]:
    """Decide whether to continue processing or validate"""
    if state["counter"] < 2:
        return "continue"
    return "validate"

def check_validation(state: WorkflowState) -> Literal["finalize", "retry"]:
    """Check if validation passed"""
    if state["error"] is None:
        return "finalize"
    return "retry"

# Build the graph
def create_state_graph() -> StateGraph:
    """Create and configure the state graph"""
    workflow = StateGraph(WorkflowState)

    # Add nodes
    workflow.add_node("initialize", initialize_node)
    workflow.add_node("process", process_node)
    workflow.add_node("validate", validate_node)
    workflow.add_node("error_handler", error_handler_node)
    workflow.add_node("finalize", finalize_node)

    # Add edges
    workflow.set_entry_point("initialize")
    workflow.add_edge("initialize", "process")

    # Conditional edge: continue processing or validate
    workflow.add_conditional_edges(
        "process",
        should_continue_processing,
        {
            "continue": "process",  # Loop back
            "validate": "validate"
        }
    )

    # Conditional edge: validation result
    workflow.add_conditional_edges(
        "validate",
        check_validation,
        {
            "finalize": "finalize",
            "retry": "error_handler"
        }
    )

    workflow.add_edge("error_handler", "process")
    workflow.add_edge("finalize", END)

    return workflow.compile()

# Example usage
if __name__ == "__main__":
    print("=" * 60)
    print("StateGraph Example - Basic Stateful Workflow")
    print("=" * 60)

    # Create the graph
    app = create_state_graph()

    # Run the workflow
    initial_state: WorkflowState = {
        "input": "Sample data",
        "counter": 0,
        "result": "",
        "error": None
    }

    print("\n🚀 Starting workflow...\n")
    final_state = app.invoke(initial_state)

    print("\n" + "=" * 60)
    print("📊 Final Results:")
    print("=" * 60)
    print(f"Counter: {final_state['counter']}")
    print(f"Result:\n{final_state['result']}")
    print("=" * 60)
