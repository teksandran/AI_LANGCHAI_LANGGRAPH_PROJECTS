"""
Example 2: PlanPrompt + PlanAndExecuteAgent + PlanAndExecuteGraph

Purpose: Separates goal planning from execution for multi-step objectives
Use Case: Long-horizon tasks like travel planning, workflow automation

This implementation demonstrates:
- Separate planning and execution phases
- Multi-step goal decomposition
- Sequential task execution with state tracking
- Plan refinement based on execution results

Run: python examples/02_plan_and_execute.py
"""

import re
from typing import TypedDict, List
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.tools import tool
from langgraph.graph import StateGraph, END
from dotenv import load_dotenv

load_dotenv()

# ============================================================================
# LAYER 1: PROMPTS - Planning and Execution Prompts
# ============================================================================

PLANNER_PROMPT = """You are an expert planning AI. Your job is to break down complex goals into actionable steps.

Given a goal, create a detailed step-by-step plan. Each step should:
1. Be specific and actionable
2. Depend on previous steps when necessary
3. Have a clear outcome

Goal: {goal}

Previous execution results (if any):
{execution_results}

Provide your plan as a numbered list of steps. If this is a replan, adjust based on the execution results.

Format your response as:
PLAN:
1. [First step]
2. [Second step]
...

If the goal is already achieved based on execution results, respond with:
COMPLETE: [summary of achievement]"""

EXECUTOR_PROMPT = """You are an expert executor AI. Your job is to execute individual steps from a plan.

Current step to execute: {current_step}

Context from previous steps:
{context}

Execute this step and provide the result. Be specific about what you did and what the outcome was.

If you need to use a tool, indicate which tool and why.
If the step is complete, provide a clear summary of the result."""

# ============================================================================
# LAYER 2: TOOLS - Execution Tools
# ============================================================================

@tool
def web_search(query: str) -> str:
    """Search the web for information."""
    print(f"🔍 Web Search: {query}")
    mock_results = {
        "hotels in Paris": "Top hotels: Hotel Le Bristol, The Ritz Paris, Four Seasons George V",
        "flight prices": "Average flight prices: $400-$800 depending on season",
        "weather forecast": "Weather: Mostly sunny, 68-75°F this week",
        "restaurants": "Top restaurants: Le Jules Verne, L'Ambroisie, Septime"
    }

    for key, value in mock_results.items():
        if key in query.lower():
            return value
    return f'Search results for "{query}": Found general information.'


@tool
def booking(item_type: str, details: str) -> str:
    """Create a booking for hotels, flights, or activities."""
    print(f"📅 Booking: {item_type} - {details}")
    import random
    conf = "".join(random.choices("ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789", k=6))
    return f"Successfully created booking placeholder for {item_type}: {details}. Confirmation: BK{conf}"


@tool
def calculator(operation: str, values: List[float]) -> str:
    """Perform calculations on numbers."""
    print(f"🧮 Calculate: {operation} on {values}")
    if operation == "sum":
        result = sum(values)
    elif operation == "average":
        result = sum(values) / len(values)
    elif operation == "max":
        result = max(values)
    elif operation == "min":
        result = min(values)
    else:
        result = values[0] if values else 0

    return f"{operation} of {values} = {result}"


# ============================================================================
# LAYER 3: STATE - Plan and Execute State
# ============================================================================

class PlanExecuteState(TypedDict):
    """State for plan and execute agent."""
    goal: str
    plan: List[str]
    current_step_index: int
    execution_results: List[str]
    is_complete: bool
    final_summary: str


# ============================================================================
# LAYER 4: AGENT NODES - Planner and Executor
# ============================================================================

def planner_node(state: PlanExecuteState) -> PlanExecuteState:
    """Planning node - creates or refines the plan."""
    print("\n📋 PLANNER NODE")

    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.7)

    execution_context = (
        "\n".join([f"Step {i + 1}: {r}" for i, r in enumerate(state["execution_results"])])
        if state["execution_results"]
        else "No previous execution results"
    )

    prompt = ChatPromptTemplate.from_template(PLANNER_PROMPT)
    response = llm.invoke(
        prompt.format_messages(goal=state["goal"], execution_results=execution_context)
    )

    content = response.content

    # Check if goal is complete
    if "COMPLETE:" in content:
        summary = content.replace("COMPLETE:", "").strip()
        print("✅ Goal marked as complete by planner")
        return {
            **state,
            "is_complete": True,
            "final_summary": summary
        }

    # Parse plan
    plan_match = re.search(r"PLAN:\s*([\s\S]*)", content)
    if not plan_match:
        print("⚠️ Could not parse plan, using raw response")
        return {
            **state,
            "plan": [content],
            "current_step_index": 0
        }

    plan_text = plan_match.group(1)
    steps = [
        re.sub(r"^\d+\.\s*", "", line.strip())
        for line in plan_text.split("\n")
        if re.match(r"^\d+\.", line.strip())
    ]

    print(f"📝 Created plan with {len(steps)} steps:")
    for i, step in enumerate(steps, 1):
        print(f"   {i}. {step}")

    return {
        **state,
        "plan": steps,
        "current_step_index": 0
    }


def executor_node(state: PlanExecuteState) -> PlanExecuteState:
    """Execution node - executes current step."""
    step_index = state["current_step_index"]
    current_step = state["plan"][step_index]

    print(f"\n⚙️ EXECUTOR NODE - Step {step_index + 1}/{len(state['plan'])}")
    print(f"   Executing: {current_step}")

    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)

    context = "\n".join(state["execution_results"]) if state["execution_results"] else "No previous results"

    prompt = ChatPromptTemplate.from_template(EXECUTOR_PROMPT)
    response = llm.invoke(
        prompt.format_messages(current_step=current_step, context=context)
    )

    result = response.content
    print(f"   ✅ Step result: {result[:100]}...")

    new_results = state["execution_results"] + [f"Step {step_index + 1}: {result}"]

    return {
        **state,
        "execution_results": new_results,
        "current_step_index": step_index + 1
    }


# ============================================================================
# LAYER 5: GRAPH - Plan and Execute Graph
# ============================================================================

def should_continue(state: PlanExecuteState) -> str:
    """Determine next step in the workflow."""
    if state["is_complete"]:
        print("🏁 Plan marked as complete")
        return "end"

    if not state["plan"] or len(state["plan"]) == 0:
        return "plan"

    if state["current_step_index"] >= len(state["plan"]):
        print("🔄 All steps executed, checking for completion...")
        return "replan"

    return "execute"


def create_plan_and_execute_graph() -> StateGraph:
    """Create the plan and execute agent graph."""
    workflow = StateGraph(PlanExecuteState)

    # Add nodes
    workflow.add_node("planner", planner_node)
    workflow.add_node("executor", executor_node)

    # Set entry point
    workflow.set_entry_point("planner")

    # Add conditional edges
    workflow.add_conditional_edges(
        "planner",
        should_continue,
        {
            "execute": "executor",
            "end": END
        }
    )

    workflow.add_conditional_edges(
        "executor",
        should_continue,
        {
            "execute": "executor",
            "replan": "planner",
            "end": END
        }
    )

    return workflow.compile()


# ============================================================================
# EXAMPLE USAGE
# ============================================================================

def main():
    """Run plan and execute examples."""
    print("=" * 80)
    print("🚀 Plan and Execute Agent Example")
    print("=" * 80)

    graph = create_plan_and_execute_graph()

    goals = [
        "Plan a 3-day trip to Paris including hotel, flights, and top attractions",
        "Calculate the total budget needed for: hotel $200/night for 3 nights, flights $600, and activities $150/day"
    ]

    for goal in goals:
        print("\n" + "=" * 80)
        print(f"🎯 Goal: {goal}")
        print("=" * 80)

        initial_state = {
            "goal": goal,
            "plan": [],
            "current_step_index": 0,
            "execution_results": [],
            "is_complete": False,
            "final_summary": ""
        }

        result = graph.invoke(initial_state)

        print("\n" + "=" * 80)
        print("📊 FINAL SUMMARY:")
        print("=" * 80)
        if result["final_summary"]:
            print(result["final_summary"])
        else:
            print("Execution completed. Results:")
            for r in result["execution_results"]:
                print(f"  - {r}")
        print()


if __name__ == "__main__":
    main()
