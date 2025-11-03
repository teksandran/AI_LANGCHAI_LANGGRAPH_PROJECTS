"""
LangSmith Monitoring and Debugging

This example demonstrates:
- Advanced tracing and monitoring
- Error tracking and debugging
- Performance monitoring
- Custom metadata and tags
- Run filtering and querying
"""
import config
from langsmith import Client, traceable
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage
from langgraph.graph import StateGraph, END
from typing import TypedDict
import time
from datetime import datetime, timedelta


# Initialize LangSmith client
client = Client()


# State definition for debugging demo
class DebugState(TypedDict):
    input: str
    step: int
    errors: list
    warnings: list
    result: str


@traceable(
    name="step_with_logging",
    metadata={"version": "1.0", "environment": "development"}
)
def process_step(state: DebugState, step_name: str) -> DebugState:
    """Process a step with detailed logging"""
    state["step"] += 1

    print(f"  Step {state['step']}: {step_name}")

    # Simulate some processing
    time.sleep(0.1)

    # Add metadata to trace
    if state["step"] > 3:
        state["warnings"].append(f"Step {state['step']}: High step count")

    return state


@traceable(name="intentional_error_handler")
def process_with_error_handling(input_text: str) -> dict:
    """Demonstrate error handling and tracking"""
    try:
        # Simulate different scenarios
        if "error" in input_text.lower():
            raise ValueError("Intentional error for demonstration")

        if "slow" in input_text.lower():
            time.sleep(2)  # Simulate slow operation

        llm = ChatOpenAI(model="gpt-3.5-turbo", temperature=0)
        response = llm.invoke([HumanMessage(content=input_text)])

        return {
            "status": "success",
            "result": response.content,
            "processing_time": "normal"
        }

    except Exception as e:
        # Error will be automatically tracked in LangSmith
        print(f"    ❌ Error occurred: {e}")
        return {
            "status": "error",
            "error_message": str(e),
            "result": None
        }


@traceable(
    name="performance_test",
    tags=["performance", "benchmark"]
)
def performance_test_function(complexity: str) -> dict:
    """Function to test performance monitoring"""
    start_time = time.time()

    llm = ChatOpenAI(model="gpt-3.5-turbo", temperature=0)

    if complexity == "simple":
        prompt = "Say hello in one word"
        iterations = 1
    elif complexity == "medium":
        prompt = "Explain a concept in 50 words"
        iterations = 3
    else:  # complex
        prompt = "Write a detailed analysis with multiple perspectives"
        iterations = 5

    results = []
    for _ in range(iterations):
        response = llm.invoke([HumanMessage(content=prompt)])
        results.append(response.content)

    elapsed = time.time() - start_time

    return {
        "complexity": complexity,
        "iterations": iterations,
        "elapsed_time": elapsed,
        "avg_time_per_iteration": elapsed / iterations
    }


def demonstrate_error_tracking():
    """Demonstrate error tracking in LangSmith"""
    print("\n" + "=" * 60)
    print("Error Tracking Demo")
    print("=" * 60)

    test_cases = [
        "Tell me about Python programming",
        "This input contains error keyword",
        "Normal query about AI",
        "Another error test case"
    ]

    for i, test_input in enumerate(test_cases, 1):
        print(f"\n  Test {i}: {test_input}")
        result = process_with_error_handling(test_input)
        print(f"    Status: {result['status']}")
        if result['status'] == 'error':
            print(f"    Error: {result['error_message']}")


def demonstrate_performance_monitoring():
    """Demonstrate performance monitoring"""
    print("\n" + "=" * 60)
    print("Performance Monitoring Demo")
    print("=" * 60)

    complexities = ["simple", "medium", "complex"]

    print("\n📊 Running performance tests...")
    for complexity in complexities:
        print(f"\n  Testing {complexity} complexity...")
        result = performance_test_function(complexity)
        print(f"    Iterations: {result['iterations']}")
        print(f"    Total time: {result['elapsed_time']:.2f}s")
        print(f"    Avg time: {result['avg_time_per_iteration']:.2f}s")


@traceable(name="tagged_operation", tags=["user_query", "production"])
def tagged_operation(query: str, user_id: str, session_id: str) -> dict:
    """Operation with custom tags and metadata"""
    llm = ChatOpenAI(model="gpt-3.5-turbo", temperature=0.7)

    # Add custom metadata
    metadata = {
        "user_id": user_id,
        "session_id": session_id,
        "timestamp": datetime.now().isoformat(),
        "environment": "demo"
    }

    response = llm.invoke([HumanMessage(content=query)])

    return {
        "query": query,
        "response": response.content,
        "metadata": metadata
    }


def demonstrate_tags_and_metadata():
    """Demonstrate using tags and metadata for filtering"""
    print("\n" + "=" * 60)
    print("Tags and Metadata Demo")
    print("=" * 60)

    print("\n🏷️  Running operations with tags and metadata...")

    # Run operations with different tags
    operations = [
        ("What is machine learning?", "user_001", "session_abc"),
        ("Explain neural networks", "user_002", "session_xyz"),
        ("Benefits of cloud computing", "user_001", "session_abc")
    ]

    for query, user_id, session_id in operations:
        result = tagged_operation(query, user_id, session_id)
        print(f"  ✓ Query: {query[:40]}...")
        print(f"    User: {user_id}, Session: {session_id}")


def query_and_filter_runs():
    """Query and filter runs with various criteria"""
    print("\n" + "=" * 60)
    print("Querying and Filtering Runs")
    print("=" * 60)

    # Query recent runs
    print("\n📋 Recent runs in project...")
    runs = list(client.list_runs(
        project_name=config.LANGCHAIN_PROJECT,
        limit=10,
        execution_order=1
    ))

    print(f"\nFound {len(runs)} recent runs:")
    for run in runs[:5]:
        print(f"  - {run.name} ({run.status})")
        if run.error:
            print(f"    ❌ Error: {run.error}")
        if run.execution_time:
            print(f"    ⏱️  Time: {run.execution_time}ms")

    # Filter runs with errors
    print("\n\n🔍 Filtering runs with errors...")
    error_runs = [run for run in runs if run.error]
    print(f"Found {len(error_runs)} runs with errors")

    for run in error_runs[:3]:
        print(f"  - {run.name}")
        print(f"    Error: {run.error}")

    # Filter by time range
    print("\n\n📅 Filtering runs from last hour...")
    one_hour_ago = datetime.now() - timedelta(hours=1)
    recent_runs = list(client.list_runs(
        project_name=config.LANGCHAIN_PROJECT,
        start_time=one_hour_ago,
        limit=10
    ))
    print(f"Found {len(recent_runs)} runs in the last hour")


def create_debug_workflow():
    """Create a workflow with detailed debugging"""
    print("\n" + "=" * 60)
    print("Debug Workflow Demo")
    print("=" * 60)

    workflow = StateGraph(DebugState)

    # Create nodes with debugging
    def init_node(state: DebugState) -> DebugState:
        return process_step(state, "Initialize")

    def process_node(state: DebugState) -> DebugState:
        return process_step(state, "Process")

    def validate_node(state: DebugState) -> DebugState:
        return process_step(state, "Validate")

    def finalize_node(state: DebugState) -> DebugState:
        state = process_step(state, "Finalize")
        state["result"] = f"Completed in {state['step']} steps"
        return state

    # Add nodes
    workflow.add_node("init", init_node)
    workflow.add_node("process", process_node)
    workflow.add_node("validate", validate_node)
    workflow.add_node("finalize", finalize_node)

    # Define edges
    workflow.set_entry_point("init")
    workflow.add_edge("init", "process")
    workflow.add_edge("process", "validate")
    workflow.add_edge("validate", "finalize")
    workflow.add_edge("finalize", END)

    app = workflow.compile()

    print("\n🔧 Running debug workflow...")
    result = app.invoke({
        "input": "test input",
        "step": 0,
        "errors": [],
        "warnings": [],
        "result": ""
    })

    print(f"\n✓ {result['result']}")
    if result["warnings"]:
        print(f"⚠️  Warnings: {len(result['warnings'])}")
        for warning in result["warnings"]:
            print(f"    - {warning}")


def main():
    """Main execution function"""
    print("=" * 60)
    print("LangSmith Monitoring & Debugging Demo")
    print("=" * 60)

    try:
        # Run all demonstrations
        demonstrate_error_tracking()
        time.sleep(1)

        demonstrate_performance_monitoring()
        time.sleep(1)

        demonstrate_tags_and_metadata()
        time.sleep(1)

        create_debug_workflow()
        time.sleep(2)

        query_and_filter_runs()

        print("\n" + "=" * 60)
        print("✓ All monitoring and debugging demos completed!")
        print(f"Check LangSmith dashboard: {config.LANGCHAIN_PROJECT}")
        print("View traces, errors, and performance metrics")
        print("=" * 60)

    except Exception as e:
        print(f"\n❌ Error: {e}")
        print("Make sure your API keys are set correctly")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
