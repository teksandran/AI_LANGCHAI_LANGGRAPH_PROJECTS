"""
Sequential/Linear Workflow using LangGraph
This demonstrates a simple linear flow where each node executes one after another.
"""

from typing import TypedDict
from langgraph.graph import StateGraph, END


class SequentialState(TypedDict):
    """State that flows through the sequential workflow."""
    input_text: str
    step1_output: str
    step2_output: str
    step3_output: str
    final_result: str


def step1_process(state: SequentialState) -> SequentialState:
    """First step: Convert text to uppercase."""
    print("📍 Step 1: Processing input...")
    state["step1_output"] = state["input_text"].upper()
    print(f"   Result: {state['step1_output']}")
    return state


def step2_process(state: SequentialState) -> SequentialState:
    """Second step: Add prefix."""
    print("📍 Step 2: Adding prefix...")
    state["step2_output"] = f"PROCESSED: {state['step1_output']}"
    print(f"   Result: {state['step2_output']}")
    return state


def step3_process(state: SequentialState) -> SequentialState:
    """Third step: Add metadata."""
    print("📍 Step 3: Adding metadata...")
    state["step3_output"] = f"{state['step2_output']} [COMPLETED]"
    print(f"   Result: {state['step3_output']}")
    return state


def finalize(state: SequentialState) -> SequentialState:
    """Final step: Set final result."""
    print("📍 Final Step: Finalizing...")
    state["final_result"] = state["step3_output"]
    print(f"   Final Result: {state['final_result']}")
    return state


def create_sequential_workflow():
    """Create and return a sequential workflow graph."""
    workflow = StateGraph(SequentialState)

    # Add nodes
    workflow.add_node("step1", step1_process)
    workflow.add_node("step2", step2_process)
    workflow.add_node("step3", step3_process)
    workflow.add_node("finalize", finalize)

    # Define linear sequence
    workflow.set_entry_point("step1")
    workflow.add_edge("step1", "step2")
    workflow.add_edge("step2", "step3")
    workflow.add_edge("step3", "finalize")
    workflow.add_edge("finalize", END)

    return workflow.compile()


def run_sequential_workflow(input_text: str):
    """Run the sequential workflow with given input."""
    print("\n" + "="*60)
    print("🔄 SEQUENTIAL/LINEAR WORKFLOW")
    print("="*60)
    print(f"Input: {input_text}\n")

    app = create_sequential_workflow()

    initial_state = {
        "input_text": input_text,
        "step1_output": "",
        "step2_output": "",
        "step3_output": "",
        "final_result": ""
    }

    result = app.invoke(initial_state)

    print("\n" + "-"*60)
    print(f"✅ Workflow Complete!")
    print(f"Final Output: {result['final_result']}")
    print("="*60 + "\n")

    return result


if __name__ == "__main__":
    # Example usage
    run_sequential_workflow("hello world from langgraph")
