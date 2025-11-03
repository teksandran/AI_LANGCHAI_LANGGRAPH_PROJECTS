"""
SubGraph / NestedGraph - Composable graph hierarchies
Demonstrates: Modular graph composition, reusable subgraphs, nested workflows
"""

from typing import TypedDict
from langgraph.graph import StateGraph, END

# State definitions
class ValidationState(TypedDict):
    """State for validation subgraph"""
    data: str
    is_valid: bool
    validation_errors: list[str]

class ProcessingState(TypedDict):
    """State for processing subgraph"""
    data: str
    processed_data: str
    processing_steps: list[str]

class MainState(TypedDict):
    """Main workflow state"""
    raw_input: str
    validated_data: str
    processed_output: str
    status: str
    errors: list[str]

# ============= VALIDATION SUBGRAPH =============
def check_format(state: ValidationState) -> ValidationState:
    """Check data format"""
    print("  🔍 Checking format...")
    errors = []

    if not state["data"]:
        errors.append("Empty data")
    elif len(state["data"]) < 3:
        errors.append("Data too short")

    return {
        **state,
        "validation_errors": errors
    }

def check_content(state: ValidationState) -> ValidationState:
    """Check data content"""
    print("  🔍 Checking content...")
    errors = state.get("validation_errors", [])

    if any(char in state["data"] for char in ["<", ">", "script"]):
        errors.append("Invalid characters detected")

    return {
        **state,
        "validation_errors": errors,
        "is_valid": len(errors) == 0
    }

def create_validation_subgraph() -> StateGraph:
    """Create validation subgraph"""
    subgraph = StateGraph(ValidationState)

    subgraph.add_node("check_format", check_format)
    subgraph.add_node("check_content", check_content)

    subgraph.set_entry_point("check_format")
    subgraph.add_edge("check_format", "check_content")
    subgraph.add_edge("check_content", END)

    return subgraph.compile()

# ============= PROCESSING SUBGRAPH =============
def normalize_data(state: ProcessingState) -> ProcessingState:
    """Normalize the data"""
    print("  ⚙️  Normalizing data...")
    normalized = state["data"].strip().lower()

    return {
        **state,
        "processed_data": normalized,
        "processing_steps": ["normalize"]
    }

def transform_data(state: ProcessingState) -> ProcessingState:
    """Transform the data"""
    print("  ⚙️  Transforming data...")
    transformed = state["processed_data"].replace(" ", "_")

    return {
        **state,
        "processed_data": transformed,
        "processing_steps": state["processing_steps"] + ["transform"]
    }

def enrich_data(state: ProcessingState) -> ProcessingState:
    """Enrich the data"""
    print("  ⚙️  Enriching data...")
    enriched = f"processed_{state['processed_data']}_v1"

    return {
        **state,
        "processed_data": enriched,
        "processing_steps": state["processing_steps"] + ["enrich"]
    }

def create_processing_subgraph() -> StateGraph:
    """Create processing subgraph"""
    subgraph = StateGraph(ProcessingState)

    subgraph.add_node("normalize", normalize_data)
    subgraph.add_node("transform", transform_data)
    subgraph.add_node("enrich", enrich_data)

    subgraph.set_entry_point("normalize")
    subgraph.add_edge("normalize", "transform")
    subgraph.add_edge("transform", "enrich")
    subgraph.add_edge("enrich", END)

    return subgraph.compile()

# ============= MAIN GRAPH =============
def input_node(state: MainState) -> MainState:
    """Receive input"""
    print("📥 Receiving input...")
    return {
        **state,
        "status": "received",
        "errors": []
    }

def validate_node(state: MainState) -> MainState:
    """Run validation subgraph"""
    print("✅ Running validation subgraph...")

    # Create validation subgraph
    validation_graph = create_validation_subgraph()

    # Run subgraph
    validation_state: ValidationState = {
        "data": state["raw_input"],
        "is_valid": False,
        "validation_errors": []
    }

    result = validation_graph.invoke(validation_state)

    if result["is_valid"]:
        return {
            **state,
            "validated_data": result["data"],
            "status": "validated"
        }
    else:
        return {
            **state,
            "errors": result["validation_errors"],
            "status": "validation_failed"
        }

def process_node(state: MainState) -> MainState:
    """Run processing subgraph"""
    print("⚙️  Running processing subgraph...")

    # Create processing subgraph
    processing_graph = create_processing_subgraph()

    # Run subgraph
    processing_state: ProcessingState = {
        "data": state["validated_data"],
        "processed_data": "",
        "processing_steps": []
    }

    result = processing_graph.invoke(processing_state)

    return {
        **state,
        "processed_output": result["processed_data"],
        "status": "processed"
    }

def output_node(state: MainState) -> MainState:
    """Output results"""
    print("📤 Generating output...")
    return {
        **state,
        "status": "completed"
    }

def error_node(state: MainState) -> MainState:
    """Handle errors"""
    print(f"❌ Validation failed: {', '.join(state['errors'])}")
    return {
        **state,
        "status": "error"
    }

def route_after_validation(state: MainState):
    """Route based on validation result"""
    if state["status"] == "validated":
        return "process"
    return "error"

def create_main_graph() -> StateGraph:
    """Create main graph with subgraphs"""
    workflow = StateGraph(MainState)

    workflow.add_node("input", input_node)
    workflow.add_node("validate", validate_node)
    workflow.add_node("process", process_node)
    workflow.add_node("output", output_node)
    workflow.add_node("error", error_node)

    workflow.set_entry_point("input")
    workflow.add_edge("input", "validate")

    workflow.add_conditional_edges(
        "validate",
        route_after_validation,
        {
            "process": "process",
            "error": "error"
        }
    )

    workflow.add_edge("process", "output")
    workflow.add_edge("output", END)
    workflow.add_edge("error", END)

    return workflow.compile()

# Example usage
if __name__ == "__main__":
    print("=" * 60)
    print("SubGraph Example - Nested Graph Composition")
    print("=" * 60)

    app = create_main_graph()

    # Test cases
    test_cases = [
        {"input": "Valid User Data", "description": "Valid input"},
        {"input": "Hi", "description": "Too short"},
        {"input": "<script>alert('xss')</script>", "description": "Invalid characters"},
        {"input": "", "description": "Empty input"}
    ]

    for i, test_case in enumerate(test_cases, 1):
        print(f"\n{'─' * 60}")
        print(f"Test Case {i}: {test_case['description']}")
        print(f"Input: '{test_case['input']}'")
        print(f"{'─' * 60}")

        initial_state: MainState = {
            "raw_input": test_case["input"],
            "validated_data": "",
            "processed_output": "",
            "status": "",
            "errors": []
        }

        final_state = app.invoke(initial_state)

        print(f"\n📊 Results:")
        print(f"  Status: {final_state['status']}")
        if final_state['status'] == 'completed':
            print(f"  Output: {final_state['processed_output']}")
        elif final_state['errors']:
            print(f"  Errors: {', '.join(final_state['errors'])}")
