"""
PlanAndExecuteGraph - Separate planning from execution
Demonstrates: Plan generation, step-by-step execution, replanning
"""

from typing import TypedDict, Literal
from langgraph.graph import StateGraph, END

# Define state
class PlanExecuteState(TypedDict):
    objective: str
    plan: list[str]
    current_step: int
    executed_steps: list[dict]
    results: list[str]
    final_output: str
    needs_replan: bool

# Node functions
def planner_node(state: PlanExecuteState) -> PlanExecuteState:
    """Generate execution plan"""
    print(f"\n📋 PLANNING for objective: '{state['objective']}'")

    objective = state["objective"].lower()

    # Generate plan based on objective
    if "report" in objective:
        plan = [
            "Gather required data",
            "Analyze the data",
            "Create visualizations",
            "Write report sections",
            "Review and finalize report"
        ]
    elif "deploy" in objective:
        plan = [
            "Run tests",
            "Build application",
            "Prepare deployment package",
            "Deploy to staging",
            "Verify deployment",
            "Deploy to production"
        ]
    elif "analyze" in objective:
        plan = [
            "Load and inspect data",
            "Clean and preprocess data",
            "Perform statistical analysis",
            "Generate insights",
            "Create summary"
        ]
    else:
        plan = [
            "Break down the objective",
            "Execute main tasks",
            "Verify results",
            "Generate output"
        ]

    print(f"\n   Generated plan with {len(plan)} steps:")
    for i, step in enumerate(plan, 1):
        print(f"   {i}. {step}")

    return {
        **state,
        "plan": plan,
        "current_step": 0,
        "needs_replan": False
    }

def executor_node(state: PlanExecuteState) -> PlanExecuteState:
    """Execute current step"""
    step_num = state["current_step"]
    step = state["plan"][step_num]

    print(f"\n⚙️  EXECUTING Step {step_num + 1}/{len(state['plan'])}: {step}")

    # Simulate execution
    import time
    time.sleep(0.3)  # Simulate work

    # Simulate success/failure
    success = True
    result = f"✓ Completed: {step}"

    # Simulate occasional issues that might need replanning
    if "deploy" in step.lower() and step_num == 3:
        success = False
        result = f"⚠️  Issue detected: Staging environment unavailable"

    executed_step = {
        "step": step,
        "step_number": step_num + 1,
        "success": success,
        "result": result
    }

    print(f"   {result}")

    return {
        **state,
        "current_step": step_num + 1,
        "executed_steps": state.get("executed_steps", []) + [executed_step],
        "results": state.get("results", []) + [result],
        "needs_replan": not success
    }

def replanner_node(state: PlanExecuteState) -> PlanExecuteState:
    """Replan if needed"""
    print(f"\n🔄 REPLANNING due to issue...")

    # Get the failed step
    failed_step = state["executed_steps"][-1]

    # Generate alternate plan
    remaining_plan = state["plan"][state["current_step"]:]
    new_steps = [
        "Switch to backup environment",
        "Retry deployment"
    ] + remaining_plan

    print(f"   Updated plan:")
    for i, step in enumerate(new_steps, 1):
        print(f"   {state['current_step'] + i}. {step}")

    return {
        **state,
        "plan": state["plan"][:state["current_step"]] + new_steps,
        "needs_replan": False
    }

def finalizer_node(state: PlanExecuteState) -> PlanExecuteState:
    """Finalize and summarize results"""
    print(f"\n✅ FINALIZING")

    successful_steps = [s for s in state["executed_steps"] if s["success"]]
    failed_steps = [s for s in state["executed_steps"] if not s["success"]]

    summary = f"""
Objective: {state['objective']}
Total steps executed: {len(state['executed_steps'])}
Successful: {len(successful_steps)}
Failed: {len(failed_steps)}
Status: {'Completed' if len(failed_steps) == 0 else 'Completed with issues'}
"""

    print(summary)

    return {
        **state,
        "final_output": summary
    }

# Routing functions
def should_replan(state: PlanExecuteState) -> Literal["replan", "continue"]:
    """Check if replanning is needed"""
    if state["needs_replan"]:
        return "replan"
    return "continue"

def should_continue_execution(state: PlanExecuteState) -> Literal["execute", "finalize"]:
    """Check if more steps to execute"""
    if state["current_step"] < len(state["plan"]):
        return "execute"
    return "finalize"

# Build the graph
def create_plan_execute_graph() -> StateGraph:
    """Create plan and execute graph"""
    workflow = StateGraph(PlanExecuteState)

    # Add nodes
    workflow.add_node("planner", planner_node)
    workflow.add_node("executor", executor_node)
    workflow.add_node("replanner", replanner_node)
    workflow.add_node("finalizer", finalizer_node)

    # Set entry point
    workflow.set_entry_point("planner")

    # Add edges
    workflow.add_edge("planner", "executor")

    # After execution, check if replanning needed
    workflow.add_conditional_edges(
        "executor",
        should_replan,
        {
            "replan": "replanner",
            "continue": "executor"  # Temporary, will be overridden
        }
    )

    # After replanning, continue execution
    workflow.add_edge("replanner", "executor")

    # Check if more steps or finalize
    workflow.add_conditional_edges(
        "executor",
        should_continue_execution,
        {
            "execute": "executor",
            "finalize": "finalizer"
        }
    )

    workflow.add_edge("finalizer", END)

    return workflow.compile()

# Example usage
if __name__ == "__main__":
    print("=" * 70)
    print("PlanAndExecuteGraph Example - Plan/Execute Separation")
    print("=" * 70)

    app = create_plan_execute_graph()

    # Test cases
    test_cases = [
        "Create a quarterly sales report",
        "Deploy application to production",
        "Analyze customer feedback data"
    ]

    for i, objective in enumerate(test_cases, 1):
        print(f"\n{'=' * 70}")
        print(f"Objective {i}: {objective}")
        print(f"{'=' * 70}")

        initial_state: PlanExecuteState = {
            "objective": objective,
            "plan": [],
            "current_step": 0,
            "executed_steps": [],
            "results": [],
            "final_output": "",
            "needs_replan": False
        }

        final_state = app.invoke(initial_state)

        print(f"\n📊 Execution Summary:")
        print(f"   Steps completed: {len(final_state['executed_steps'])}")
        print(f"   Success rate: {sum(1 for s in final_state['executed_steps'] if s['success'])}/{len(final_state['executed_steps'])}")
