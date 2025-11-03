"""
SubGraph and NestedGraph Implementation
Demonstrates how to compose graphs within graphs
"""

from typing import TypedDict, Annotated, Literal
from langgraph.graph import StateGraph, END
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage
import operator


# States for different graph levels
class InnerState(TypedDict):
    """State for inner/sub graph"""
    data: str
    processed: bool
    result: str


class OuterState(TypedDict):
    """State for outer/parent graph"""
    messages: Annotated[list[BaseMessage], operator.add]
    sub_results: list[str]
    final_output: str


# Inner Graph (SubGraph) Nodes
def preprocess(state: InnerState) -> InnerState:
    """Preprocess data in subgraph"""
    data = state.get("data", "")
    processed_data = f"[PREPROCESSED: {data.upper()}]"
    return {
        "data": processed_data,
        "processed": True,
        "result": ""
    }


def validate(state: InnerState) -> InnerState:
    """Validate data in subgraph"""
    data = state.get("data", "")
    is_valid = len(data) > 0
    validation_msg = "VALID" if is_valid else "INVALID"
    return {
        "data": state["data"],
        "processed": state["processed"],
        "result": f"{validation_msg}: {data}"
    }


def transform(state: InnerState) -> InnerState:
    """Transform data in subgraph"""
    result = state.get("result", "")
    transformed = f"[TRANSFORMED: {result}]"
    return {
        "data": state["data"],
        "processed": state["processed"],
        "result": transformed
    }


# Create Inner SubGraph
def create_inner_subgraph():
    """Create a subgraph for data processing"""
    workflow = StateGraph(InnerState)

    # Add nodes
    workflow.add_node("preprocess", preprocess)
    workflow.add_node("validate", validate)
    workflow.add_node("transform", transform)

    # Set entry and edges
    workflow.set_entry_point("preprocess")
    workflow.add_edge("preprocess", "validate")
    workflow.add_edge("validate", "transform")
    workflow.add_edge("transform", END)

    return workflow.compile()


# Outer Graph Nodes
def initialize(state: OuterState) -> OuterState:
    """Initialize outer graph"""
    return {
        "messages": [AIMessage(content="Initializing nested graph processing...")],
        "sub_results": [],
        "final_output": ""
    }


def call_subgraph_1(state: OuterState) -> OuterState:
    """Call first subgraph instance"""
    subgraph = create_inner_subgraph()

    # Prepare input for subgraph
    sub_input = {
        "data": "input_data_1",
        "processed": False,
        "result": ""
    }

    # Invoke subgraph
    sub_result = subgraph.invoke(sub_input)

    return {
        "messages": [AIMessage(content=f"SubGraph 1 completed: {sub_result['result']}")],
        "sub_results": [sub_result["result"]],
        "final_output": state.get("final_output", "")
    }


def call_subgraph_2(state: OuterState) -> OuterState:
    """Call second subgraph instance"""
    subgraph = create_inner_subgraph()

    # Prepare input for subgraph
    sub_input = {
        "data": "input_data_2",
        "processed": False,
        "result": ""
    }

    # Invoke subgraph
    sub_result = subgraph.invoke(sub_input)

    return {
        "messages": [AIMessage(content=f"SubGraph 2 completed: {sub_result['result']}")],
        "sub_results": [sub_result["result"]],
        "final_output": state.get("final_output", "")
    }


def aggregate_results(state: OuterState) -> OuterState:
    """Aggregate results from all subgraphs"""
    sub_results = state.get("sub_results", [])
    final_output = " | ".join(sub_results)

    return {
        "messages": [AIMessage(content=f"Aggregated results: {final_output}")],
        "sub_results": state["sub_results"],
        "final_output": final_output
    }


# Create Outer Graph with Nested SubGraphs
def create_nested_graph():
    """Create main graph with nested subgraphs"""
    workflow = StateGraph(OuterState)

    # Add nodes
    workflow.add_node("initialize", initialize)
    workflow.add_node("subgraph_1", call_subgraph_1)
    workflow.add_node("subgraph_2", call_subgraph_2)
    workflow.add_node("aggregate", aggregate_results)

    # Set entry and edges
    workflow.set_entry_point("initialize")
    workflow.add_edge("initialize", "subgraph_1")
    workflow.add_edge("subgraph_1", "subgraph_2")
    workflow.add_edge("subgraph_2", "aggregate")
    workflow.add_edge("aggregate", END)

    return workflow.compile()


# Advanced Example: Dynamic Subgraph Routing
class DynamicState(TypedDict):
    """State for dynamic subgraph routing"""
    messages: Annotated[list[BaseMessage], operator.add]
    task_type: str
    results: dict


def classify_task(state: DynamicState) -> DynamicState:
    """Classify the task to determine which subgraph to use"""
    # In real scenario, this would use LLM to classify
    task_type = "analysis"  # Could be: analysis, generation, summarization

    return {
        "messages": [AIMessage(content=f"Task classified as: {task_type}")],
        "task_type": task_type,
        "results": {}
    }


def analysis_subgraph_node(state: DynamicState) -> DynamicState:
    """Execute analysis subgraph"""
    # Create and run analysis-specific subgraph
    inner_graph = create_inner_subgraph()
    result = inner_graph.invoke({
        "data": "analysis_data",
        "processed": False,
        "result": ""
    })

    return {
        "messages": [AIMessage(content="Analysis subgraph completed")],
        "task_type": state["task_type"],
        "results": {"analysis": result["result"]}
    }


def generation_subgraph_node(state: DynamicState) -> DynamicState:
    """Execute generation subgraph"""
    inner_graph = create_inner_subgraph()
    result = inner_graph.invoke({
        "data": "generation_data",
        "processed": False,
        "result": ""
    })

    return {
        "messages": [AIMessage(content="Generation subgraph completed")],
        "task_type": state["task_type"],
        "results": {"generation": result["result"]}
    }


def summarization_subgraph_node(state: DynamicState) -> DynamicState:
    """Execute summarization subgraph"""
    inner_graph = create_inner_subgraph()
    result = inner_graph.invoke({
        "data": "summarization_data",
        "processed": False,
        "result": ""
    })

    return {
        "messages": [AIMessage(content="Summarization subgraph completed")],
        "task_type": state["task_type"],
        "results": {"summarization": result["result"]}
    }


def route_to_subgraph(state: DynamicState) -> Literal["analysis", "generation", "summarization"]:
    """Route to appropriate subgraph based on task type"""
    task_type = state.get("task_type", "analysis")
    return task_type


def finalize(state: DynamicState) -> DynamicState:
    """Finalize processing"""
    results = state.get("results", {})
    return {
        "messages": [AIMessage(content=f"Processing complete. Results: {results}")],
        "task_type": state["task_type"],
        "results": results
    }


def create_dynamic_subgraph_router():
    """Create graph with dynamic subgraph routing"""
    workflow = StateGraph(DynamicState)

    # Add nodes
    workflow.add_node("classify", classify_task)
    workflow.add_node("analysis", analysis_subgraph_node)
    workflow.add_node("generation", generation_subgraph_node)
    workflow.add_node("summarization", summarization_subgraph_node)
    workflow.add_node("finalize", finalize)

    # Set entry
    workflow.set_entry_point("classify")

    # Dynamic routing to different subgraphs
    workflow.add_conditional_edges(
        "classify",
        route_to_subgraph,
        {
            "analysis": "analysis",
            "generation": "generation",
            "summarization": "summarization"
        }
    )

    # All subgraphs lead to finalize
    workflow.add_edge("analysis", "finalize")
    workflow.add_edge("generation", "finalize")
    workflow.add_edge("summarization", "finalize")
    workflow.add_edge("finalize", END)

    return workflow.compile()


if __name__ == "__main__":
    print("Testing SubGraph and Nested Graph Examples\n")

    # Test basic nested graph
    print("1. Testing Nested Graph:")
    print("-" * 50)
    nested_graph = create_nested_graph()

    initial_state = {
        "messages": [],
        "sub_results": [],
        "final_output": ""
    }

    result = nested_graph.invoke(initial_state)
    print(f"Final Output: {result['final_output']}")
    print("\nMessages:")
    for msg in result["messages"]:
        print(f"  - {msg.content}")

    # Test dynamic subgraph routing
    print("\n\n2. Testing Dynamic Subgraph Router:")
    print("-" * 50)
    dynamic_graph = create_dynamic_subgraph_router()

    dynamic_state = {
        "messages": [HumanMessage(content="Analyze this data")],
        "task_type": "",
        "results": {}
    }

    result = dynamic_graph.invoke(dynamic_state)
    print(f"Task Type: {result['task_type']}")
    print(f"Results: {result['results']}")
    print("\nMessages:")
    for msg in result["messages"]:
        print(f"  - {msg.content}")
