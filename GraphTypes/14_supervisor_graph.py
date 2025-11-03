"""
SupervisorGraph - Hierarchical task management
Demonstrates: Task delegation, agent supervision, coordination
"""

from typing import TypedDict, Literal
from langgraph.graph import StateGraph, END

# Define state
class SupervisorState(TypedDict):
    task: str
    task_breakdown: list[dict]
    agent_assignments: dict[str, list[str]]
    agent_outputs: dict[str, str]
    current_subtask: dict | None
    completed_subtasks: list[str]
    overall_progress: float
    final_result: str

# Define available agents
AVAILABLE_AGENTS = {
    "researcher": {
        "capabilities": ["research", "information gathering", "data collection"],
        "description": "Gathers and compiles information"
    },
    "analyst": {
        "capabilities": ["analysis", "evaluation", "comparison"],
        "description": "Analyzes data and provides insights"
    },
    "coder": {
        "capabilities": ["coding", "implementation", "debugging"],
        "description": "Writes and debugs code"
    },
    "writer": {
        "capabilities": ["writing", "documentation", "reporting"],
        "description": "Creates written content and documentation"
    },
    "reviewer": {
        "capabilities": ["review", "quality check", "validation"],
        "description": "Reviews and validates outputs"
    }
}

# Node functions
def supervisor_planning_node(state: SupervisorState) -> SupervisorState:
    """Supervisor analyzes task and creates breakdown"""
    print(f"\n👔 SUPERVISOR: Planning task execution...")
    print(f"   Task: {state['task']}")

    task = state["task"].lower()

    # Break down task into subtasks
    subtasks = []

    if "analysis" in task or "report" in task:
        subtasks = [
            {"id": "research", "description": "Gather relevant data and information", "agent": "researcher"},
            {"id": "analyze", "description": "Analyze the collected data", "agent": "analyst"},
            {"id": "write", "description": "Write comprehensive report", "agent": "writer"},
            {"id": "review", "description": "Review and validate report", "agent": "reviewer"}
        ]
    elif "implement" in task or "build" in task or "code" in task:
        subtasks = [
            {"id": "design", "description": "Research and design solution", "agent": "researcher"},
            {"id": "implement", "description": "Implement the solution", "agent": "coder"},
            {"id": "review", "description": "Code review and testing", "agent": "reviewer"}
        ]
    elif "research" in task:
        subtasks = [
            {"id": "research", "description": "Conduct comprehensive research", "agent": "researcher"},
            {"id": "analyze", "description": "Analyze findings", "agent": "analyst"},
            {"id": "document", "description": "Document results", "agent": "writer"}
        ]
    else:
        # Generic task breakdown
        subtasks = [
            {"id": "research", "description": "Gather information", "agent": "researcher"},
            {"id": "process", "description": "Process information", "agent": "analyst"},
            {"id": "finalize", "description": "Create deliverable", "agent": "writer"}
        ]

    print(f"\n   Task breakdown ({len(subtasks)} subtasks):")
    for i, subtask in enumerate(subtasks, 1):
        print(f"     {i}. {subtask['description']} → {subtask['agent']}")

    # Create agent assignments
    agent_assignments = {}
    for subtask in subtasks:
        agent = subtask["agent"]
        if agent not in agent_assignments:
            agent_assignments[agent] = []
        agent_assignments[agent].append(subtask["id"])

    return {
        **state,
        "task_breakdown": subtasks,
        "agent_assignments": agent_assignments,
        "completed_subtasks": [],
        "agent_outputs": {}
    }

def task_dispatcher_node(state: SupervisorState) -> SupervisorState:
    """Dispatch next subtask to appropriate agent"""
    print(f"\n📤 DISPATCHER: Assigning next task...")

    completed = state.get("completed_subtasks", [])
    all_subtasks = state["task_breakdown"]

    # Find next uncompleted subtask
    for subtask in all_subtasks:
        if subtask["id"] not in completed:
            print(f"   Dispatching to {subtask['agent']}: {subtask['description']}")
            return {
                **state,
                "current_subtask": subtask
            }

    # All tasks completed
    print(f"   All subtasks completed")
    return {
        **state,
        "current_subtask": None
    }

def agent_executor_node(state: SupervisorState) -> SupervisorState:
    """Execute current subtask with assigned agent"""
    print(f"\n🤖 AGENT EXECUTION:")

    subtask = state["current_subtask"]
    agent_name = subtask["agent"]

    print(f"   Agent: {agent_name}")
    print(f"   Task: {subtask['description']}")

    # Simulate agent work
    import time
    time.sleep(0.2)  # Simulate processing

    # Get previous outputs for context
    agent_outputs = state.get("agent_outputs", {})

    # Simulate agent output based on role
    if agent_name == "researcher":
        output = f"Research findings: Collected data on {state['task'][:30]}. Key insights: [Data point 1], [Data point 2], [Data point 3]."
    elif agent_name == "analyst":
        prev_research = agent_outputs.get("researcher", "previous data")
        output = f"Analysis: Based on {prev_research[:30]}... Identified 3 trends, 2 opportunities, and 1 risk."
    elif agent_name == "coder":
        output = f"Implementation complete: Created solution with 5 functions, 10 tests, full documentation."
    elif agent_name == "writer":
        prev_analysis = agent_outputs.get("analyst", "the analysis")
        output = f"Report: Comprehensive document covering {prev_analysis[:20]}... Includes executive summary, detailed sections, and recommendations."
    elif agent_name == "reviewer":
        output = f"Review: Quality check passed. Minor formatting issues corrected. Ready for delivery."
    else:
        output = f"Completed: {subtask['description']}"

    print(f"   ✓ Output: {output[:80]}...")

    # Update outputs and completed tasks
    return {
        **state,
        "agent_outputs": {
            **agent_outputs,
            agent_name: output
        },
        "completed_subtasks": state.get("completed_subtasks", []) + [subtask["id"]]
    }

def progress_monitor_node(state: SupervisorState) -> SupervisorState:
    """Monitor and report progress"""
    print(f"\n📊 PROGRESS MONITOR:")

    completed = len(state.get("completed_subtasks", []))
    total = len(state["task_breakdown"])
    progress = (completed / total) * 100 if total > 0 else 0

    print(f"   Progress: {completed}/{total} subtasks completed ({progress:.0f}%)")

    # Check for issues
    if progress < 50:
        status = "In progress"
    elif progress < 100:
        status = "Nearing completion"
    else:
        status = "All tasks completed"

    print(f"   Status: {status}")

    return {
        **state,
        "overall_progress": progress
    }

def supervisor_integration_node(state: SupervisorState) -> SupervisorState:
    """Supervisor integrates all agent outputs"""
    print(f"\n👔 SUPERVISOR: Integrating results...")

    agent_outputs = state["agent_outputs"]

    # Combine all outputs into final result
    result_parts = [
        f"TASK: {state['task']}",
        "\nEXECUTION SUMMARY:",
        f"- Completed {len(state['completed_subtasks'])} subtasks",
        f"- Involved {len(agent_outputs)} agents",
        "\nOUTPUTS:"
    ]

    for agent_name, output in agent_outputs.items():
        result_parts.append(f"\n{agent_name.upper()}: {output}")

    final_result = "\n".join(result_parts)

    print(f"   Integration complete")
    print(f"   Final result: {len(final_result)} characters")

    return {
        **state,
        "final_result": final_result
    }

# Routing functions
def should_continue_execution(state: SupervisorState) -> Literal["continue", "finalize"]:
    """Check if more subtasks to execute"""
    if state.get("current_subtask") is None:
        return "finalize"
    return "continue"

# Build the graph
def create_supervisor_graph() -> StateGraph:
    """Create supervisor graph"""
    workflow = StateGraph(SupervisorState)

    # Add nodes
    workflow.add_node("supervisor_planning", supervisor_planning_node)
    workflow.add_node("task_dispatcher", task_dispatcher_node)
    workflow.add_node("agent_executor", agent_executor_node)
    workflow.add_node("progress_monitor", progress_monitor_node)
    workflow.add_node("supervisor_integration", supervisor_integration_node)

    # Set entry point
    workflow.set_entry_point("supervisor_planning")

    # Add edges
    workflow.add_edge("supervisor_planning", "task_dispatcher")

    # Conditional routing
    workflow.add_conditional_edges(
        "task_dispatcher",
        should_continue_execution,
        {
            "continue": "agent_executor",
            "finalize": "supervisor_integration"
        }
    )

    workflow.add_edge("agent_executor", "progress_monitor")
    workflow.add_edge("progress_monitor", "task_dispatcher")  # Loop back
    workflow.add_edge("supervisor_integration", END)

    return workflow.compile()

# Example usage
if __name__ == "__main__":
    print("=" * 70)
    print("SupervisorGraph Example - Hierarchical Task Management")
    print("=" * 70)

    app = create_supervisor_graph()

    # Test cases
    test_cases = [
        "Create a market analysis report for Q4",
        "Implement a user authentication system",
        "Research and document best practices for API design"
    ]

    for i, task in enumerate(test_cases, 1):
        print(f"\n{'=' * 70}")
        print(f"Task {i}")
        print(f"{'=' * 70}")

        initial_state: SupervisorState = {
            "task": task,
            "task_breakdown": [],
            "agent_assignments": {},
            "agent_outputs": {},
            "current_subtask": None,
            "completed_subtasks": [],
            "overall_progress": 0.0,
            "final_result": ""
        }

        final_state = app.invoke(initial_state)

        print(f"\n{'=' * 70}")
        print("FINAL REPORT")
        print(f"{'=' * 70}")
        print(final_state["final_result"])
        print(f"\nOverall Progress: {final_state['overall_progress']:.0f}%")
