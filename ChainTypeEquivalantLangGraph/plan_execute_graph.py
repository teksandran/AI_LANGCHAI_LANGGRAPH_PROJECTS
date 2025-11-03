"""
Plan-and-Execute Graph Implementation
Implements the Plan-Execute pattern: Plan -> Execute steps -> Replan if needed
"""

from typing import TypedDict, Annotated, Literal
from langgraph.graph import StateGraph, END
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage, SystemMessage
from langchain_openai import ChatOpenAI
from langchain_core.tools import tool
import operator
import json


# Tools for execution
@tool
def execute_calculation(expression: str) -> str:
    """Execute a calculation step"""
    try:
        result = eval(expression, {"__builtins__": {}}, {})
        return f"Calculated: {result}"
    except Exception as e:
        return f"Calculation error: {str(e)}"


@tool
def gather_information(topic: str) -> str:
    """Gather information about a topic"""
    knowledge_base = {
        "python": "Python is a versatile programming language used for web development, data science, AI, and more.",
        "langgraph": "LangGraph is a framework for building stateful, multi-step applications with LLMs.",
        "planning": "Planning involves breaking down complex tasks into manageable steps.",
        "execution": "Execution is the process of carrying out planned steps to achieve a goal."
    }

    topic_lower = topic.lower()
    for key, value in knowledge_base.items():
        if key in topic_lower:
            return value

    return f"General information about {topic}: Available upon further research."


@tool
def write_content(content_type: str, topic: str) -> str:
    """Write content of a specific type"""
    return f"Created {content_type} about {topic}: [Content would be generated here]"


# Plan-Execute State
class PlanExecuteState(TypedDict):
    """State for Plan-Execute pattern"""
    messages: Annotated[list[BaseMessage], operator.add]
    original_task: str
    plan: list[str]
    executed_steps: list[dict]
    current_step_index: int
    observations: list[str]
    replanning_count: int
    final_output: str


# Node Functions
def create_plan(state: PlanExecuteState) -> PlanExecuteState:
    """Create an execution plan for the task"""
    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)

    system_prompt = """You are a planning expert. Break down the given task into clear, executable steps.

Available capabilities:
- execute_calculation(expression): Perform calculations
- gather_information(topic): Research topics
- write_content(content_type, topic): Create content

Provide a numbered plan with 3-5 steps. Format:
1. [First step]
2. [Second step]
...
"""

    task = state.get("original_task", "")
    messages = [
        SystemMessage(content=system_prompt),
        HumanMessage(content=f"Task: {task}\n\nCreate a step-by-step plan:")
    ]

    response = llm.invoke(messages)
    plan_text = response.content

    # Parse plan into steps
    plan_steps = []
    for line in plan_text.split('\n'):
        line = line.strip()
        if line and (line[0].isdigit() or line.startswith('-') or line.startswith('*')):
            # Remove numbering and bullet points
            step = line.split('.', 1)[-1].strip() if '.' in line else line[1:].strip()
            if step:
                plan_steps.append(step)

    return {
        "messages": [AIMessage(content=f"Plan created with {len(plan_steps)} steps:\n{plan_text}")],
        "original_task": task,
        "plan": plan_steps,
        "executed_steps": [],
        "current_step_index": 0,
        "observations": [],
        "replanning_count": 0,
        "final_output": ""
    }


def execute_step(state: PlanExecuteState) -> PlanExecuteState:
    """Execute the current step of the plan"""
    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)

    plan = state.get("plan", [])
    current_index = state.get("current_step_index", 0)

    if current_index >= len(plan):
        return {
            "messages": [AIMessage(content="All steps completed")],
            "original_task": state["original_task"],
            "plan": plan,
            "executed_steps": state.get("executed_steps", []),
            "current_step_index": current_index,
            "observations": [],
            "replanning_count": state.get("replanning_count", 0),
            "final_output": ""
        }

    current_step = plan[current_index]

    system_prompt = """You are an execution agent. Execute the given step using available tools.

Available tools:
- execute_calculation(expression)
- gather_information(topic)
- write_content(content_type, topic)

Provide the tool call needed to execute this step, or indicate if it can be done without tools.
Format: TOOL: tool_name(arguments) OR DIRECT: [direct execution result]
"""

    messages = [
        SystemMessage(content=system_prompt),
        HumanMessage(content=f"Execute this step: {current_step}")
    ]

    response = llm.invoke(messages)
    execution_plan = response.content

    # Execute the step
    observation = ""
    tool_used = None

    if "execute_calculation(" in execution_plan:
        try:
            expr = execution_plan.split("execute_calculation(")[1].split(")")[0].strip('"\'')
            observation = execute_calculation.invoke({"expression": expr})
            tool_used = "execute_calculation"
        except Exception as e:
            observation = f"Error: {str(e)}"

    elif "gather_information(" in execution_plan:
        try:
            topic = execution_plan.split("gather_information(")[1].split(")")[0].strip('"\'')
            observation = gather_information.invoke({"topic": topic})
            tool_used = "gather_information"
        except Exception as e:
            observation = f"Error: {str(e)}"

    elif "write_content(" in execution_plan:
        try:
            args = execution_plan.split("write_content(")[1].split(")")[0]
            parts = [p.strip().strip('"\'') for p in args.split(',')]
            observation = write_content.invoke({
                "content_type": parts[0] if len(parts) > 0 else "document",
                "topic": parts[1] if len(parts) > 1 else "general"
            })
            tool_used = "write_content"
        except Exception as e:
            observation = f"Error: {str(e)}"

    else:
        observation = f"Step executed directly: {execution_plan}"

    executed_step = {
        "step": current_step,
        "index": current_index,
        "execution": execution_plan,
        "observation": observation,
        "tool": tool_used
    }

    return {
        "messages": [AIMessage(content=f"Step {current_index + 1}: {current_step}\nResult: {observation}")],
        "original_task": state["original_task"],
        "plan": plan,
        "executed_steps": [executed_step],
        "current_step_index": current_index + 1,
        "observations": [observation],
        "replanning_count": state.get("replanning_count", 0),
        "final_output": ""
    }


def check_progress(state: PlanExecuteState) -> PlanExecuteState:
    """Check if the plan is on track or needs replanning"""
    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)

    executed_steps = state.get("executed_steps", [])
    plan = state.get("plan", [])
    current_index = state.get("current_step_index", 0)

    # Build execution summary
    summary = f"Original task: {state.get('original_task', '')}\n\n"
    summary += f"Plan ({len(plan)} steps):\n"
    for i, step in enumerate(plan):
        summary += f"{i+1}. {step}\n"

    summary += f"\nExecuted steps ({len(executed_steps)}):\n"
    for step_info in executed_steps:
        summary += f"- Step {step_info['index']+1}: {step_info['step']}\n"
        summary += f"  Result: {step_info['observation']}\n"

    system_prompt = """You are a progress evaluator. Determine if:
1. The plan is working well (respond: CONTINUE)
2. We need to replan (respond: REPLAN)
3. We're done (respond: DONE)

Provide your assessment and reasoning.
"""

    messages = [
        SystemMessage(content=system_prompt),
        HumanMessage(content=summary)
    ]

    response = llm.invoke(messages)
    assessment = response.content

    return {
        "messages": [AIMessage(content=f"Progress check: {assessment}")],
        "original_task": state["original_task"],
        "plan": plan,
        "executed_steps": executed_steps,
        "current_step_index": current_index,
        "observations": [assessment],
        "replanning_count": state.get("replanning_count", 0),
        "final_output": ""
    }


def replan(state: PlanExecuteState) -> PlanExecuteState:
    """Create a new plan based on progress so far"""
    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)

    executed_steps = state.get("executed_steps", [])
    original_plan = state.get("plan", [])

    system_prompt = """You are a replanning expert. Based on what has been accomplished, create a new plan for the remaining work.

Consider:
- What has been successfully completed
- What still needs to be done
- Any issues encountered

Provide a numbered plan for the remaining steps.
"""

    summary = f"Original task: {state.get('original_task', '')}\n\n"
    summary += "Completed steps:\n"
    for step_info in executed_steps:
        summary += f"- {step_info['step']}: {step_info['observation']}\n"

    messages = [
        SystemMessage(content=system_prompt),
        HumanMessage(content=f"{summary}\n\nCreate a new plan for remaining work:")
    ]

    response = llm.invoke(messages)
    new_plan_text = response.content

    # Parse new plan
    new_plan = []
    for line in new_plan_text.split('\n'):
        line = line.strip()
        if line and (line[0].isdigit() or line.startswith('-')):
            step = line.split('.', 1)[-1].strip() if '.' in line else line[1:].strip()
            if step:
                new_plan.append(step)

    return {
        "messages": [AIMessage(content=f"Replanned with {len(new_plan)} new steps:\n{new_plan_text}")],
        "original_task": state["original_task"],
        "plan": new_plan,
        "executed_steps": executed_steps,
        "current_step_index": 0,  # Reset to start of new plan
        "observations": [],
        "replanning_count": state.get("replanning_count", 0) + 1,
        "final_output": ""
    }


def finalize(state: PlanExecuteState) -> PlanExecuteState:
    """Finalize and produce final output"""
    executed_steps = state.get("executed_steps", [])

    # Compile results
    final_output = f"Task: {state.get('original_task', '')}\n\n"
    final_output += f"Completed {len(executed_steps)} steps:\n"

    for step_info in executed_steps:
        final_output += f"\n{step_info['index']+1}. {step_info['step']}\n"
        final_output += f"   Result: {step_info['observation']}\n"

    return {
        "messages": [AIMessage(content=f"Task completed!\n\n{final_output}")],
        "original_task": state["original_task"],
        "plan": state["plan"],
        "executed_steps": executed_steps,
        "current_step_index": state["current_step_index"],
        "observations": [],
        "replanning_count": state.get("replanning_count", 0),
        "final_output": final_output
    }


# Router Functions
def should_continue_execution(state: PlanExecuteState) -> Literal["execute", "check_progress"]:
    """Decide whether to execute next step or check progress"""
    current_index = state.get("current_step_index", 0)
    plan = state.get("plan", [])

    if current_index < len(plan):
        return "execute"
    return "check_progress"


def should_replan_or_finish(state: PlanExecuteState) -> Literal["replan", "finalize", "execute"]:
    """Decide whether to replan, finish, or continue"""
    observations = state.get("observations", [])
    current_index = state.get("current_step_index", 0)
    plan = state.get("plan", [])
    replanning_count = state.get("replanning_count", 0)

    # Check last observation
    if observations:
        last_obs = observations[-1].upper()

        if "DONE" in last_obs:
            return "finalize"

        if "REPLAN" in last_obs and replanning_count < 2:
            return "replan"

    # Continue if there are more steps
    if current_index < len(plan):
        return "execute"

    return "finalize"


# Build the Graph
def create_plan_execute_graph():
    """Create a Plan-and-Execute graph"""

    workflow = StateGraph(PlanExecuteState)

    # Add nodes
    workflow.add_node("plan", create_plan)
    workflow.add_node("execute", execute_step)
    workflow.add_node("check_progress", check_progress)
    workflow.add_node("replan", replan)
    workflow.add_node("finalize", finalize)

    # Set entry point
    workflow.set_entry_point("plan")

    # Add edges
    workflow.add_edge("plan", "execute")

    # Conditional edge after execution
    workflow.add_conditional_edges(
        "execute",
        should_continue_execution,
        {
            "execute": "execute",
            "check_progress": "check_progress"
        }
    )

    # Conditional edge after checking progress
    workflow.add_conditional_edges(
        "check_progress",
        should_replan_or_finish,
        {
            "replan": "replan",
            "execute": "execute",
            "finalize": "finalize"
        }
    )

    # After replanning, go back to execution
    workflow.add_edge("replan", "execute")

    # Finalize ends the graph
    workflow.add_edge("finalize", END)

    return workflow.compile()


if __name__ == "__main__":
    print("Plan-and-Execute Graph Example\n")
    print("=" * 50)

    graph = create_plan_execute_graph()

    initial_state = {
        "messages": [HumanMessage(content="Create a blog post about LangGraph")],
        "original_task": "Create a blog post about LangGraph",
        "plan": [],
        "executed_steps": [],
        "current_step_index": 0,
        "observations": [],
        "replanning_count": 0,
        "final_output": ""
    }

    result = graph.invoke(initial_state)

    print("\nFinal Output:")
    print("-" * 50)
    print(result.get("final_output", "No output"))

    print(f"\n\nReplanning occurred: {result['replanning_count']} times")
    print(f"Total steps executed: {len(result['executed_steps'])}")
