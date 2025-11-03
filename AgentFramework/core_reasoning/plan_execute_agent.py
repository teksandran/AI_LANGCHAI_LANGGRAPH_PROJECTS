"""
Plan-Execute Agent Implementation
Agent first creates a plan, then executes each step sequentially.
"""

from typing import TypedDict, Annotated, Sequence, List, Dict
from langchain_openai import ChatOpenAI
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage, SystemMessage
from langchain_core.tools import tool
from langgraph.graph import StateGraph, END
import operator
import json
from dotenv import load_dotenv

load_dotenv()


@tool
def research_tool(topic: str) -> str:
    """Research a topic and return information."""
    return f"Research findings for '{topic}': [Simulated research data - integrate with real search API]"


@tool
def analyze_tool(data: str) -> str:
    """Analyze data and extract insights."""
    return f"Analysis of '{data}': [Simulated analysis - integrate with real analysis logic]"


@tool
def summarize_tool(content: str) -> str:
    """Summarize content into key points."""
    return f"Summary: [Simulated summary of the content]"


class PlanExecuteState(TypedDict):
    messages: Annotated[Sequence[BaseMessage], operator.add]
    task: str
    plan: List[Dict[str, str]]
    current_step: int
    step_results: List[str]
    final_response: str


def create_plan_execute_agent():
    """Create a Plan-Execute agent."""

    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)

    def create_plan(state: PlanExecuteState):
        """Create a plan for the task."""
        messages = state["messages"]
        task = state.get("task", "")

        if not task:
            for msg in messages:
                if isinstance(msg, HumanMessage):
                    task = msg.content
                    break

        system_prompt = SystemMessage(content="""You are an expert planner. Break down the task into a clear, step-by-step plan.

Return a JSON list of steps where each step has:
- "step_number": integer
- "action": what to do
- "tool": which tool to use (research_tool, analyze_tool, summarize_tool, or "none")
- "description": brief description

Example format:
[
    {"step_number": 1, "action": "Research topic X", "tool": "research_tool", "description": "Gather information"},
    {"step_number": 2, "action": "Analyze findings", "tool": "analyze_tool", "description": "Process data"}
]
""")

        planning_prompt = f"Create a detailed plan for this task: {task}"
        response = llm.invoke([system_prompt, HumanMessage(content=planning_prompt)])

        # Try to parse the plan
        try:
            # Extract JSON from response
            content = response.content
            if "```json" in content:
                content = content.split("```json")[1].split("```")[0]
            elif "```" in content:
                content = content.split("```")[1].split("```")[0]

            plan = json.loads(content.strip())
        except:
            # Fallback plan
            plan = [
                {"step_number": 1, "action": task, "tool": "none", "description": "Complete the task"}
            ]

        plan_message = AIMessage(content=f"📋 Created plan with {len(plan)} steps:\n{json.dumps(plan, indent=2)}")

        return {
            "messages": [plan_message],
            "task": task,
            "plan": plan,
            "current_step": 0
        }

    def execute_step(state: PlanExecuteState):
        """Execute the current step of the plan."""
        plan = state.get("plan", [])
        current_step = state.get("current_step", 0)
        step_results = state.get("step_results", [])

        if current_step >= len(plan):
            return {"messages": [], "step_results": step_results}

        step = plan[current_step]
        tool_name = step.get("tool", "none")
        action = step.get("action", "")

        # Execute the appropriate tool
        result = ""
        if tool_name == "research_tool":
            result = research_tool.invoke({"topic": action})
        elif tool_name == "analyze_tool":
            result = analyze_tool.invoke({"data": action})
        elif tool_name == "summarize_tool":
            result = summarize_tool.invoke({"content": action})
        else:
            result = f"Executed: {action}"

        step_results.append(result)

        step_message = AIMessage(
            content=f"✅ Step {current_step + 1}/{len(plan)}: {step['action']}\nResult: {result}"
        )

        return {
            "messages": [step_message],
            "current_step": current_step + 1,
            "step_results": step_results
        }

    def should_continue(state: PlanExecuteState):
        """Check if there are more steps to execute."""
        plan = state.get("plan", [])
        current_step = state.get("current_step", 0)

        if current_step >= len(plan):
            return "finalize"
        return "continue"

    def finalize_response(state: PlanExecuteState):
        """Create final response based on all step results."""
        task = state.get("task", "")
        step_results = state.get("step_results", [])

        system_prompt = SystemMessage(content="""You are synthesizing the results of a multi-step plan into a final response.

Review all the step results and provide a clear, comprehensive final answer to the original task.""")

        results_summary = "\n\n".join([f"Step {i+1} result: {r}" for i, r in enumerate(step_results)])
        final_prompt = f"Original task: {task}\n\n{results_summary}\n\nProvide the final answer:"

        response = llm.invoke([system_prompt, HumanMessage(content=final_prompt)])

        return {
            "messages": [response],
            "final_response": response.content
        }

    # Create the graph
    workflow = StateGraph(PlanExecuteState)

    # Add nodes
    workflow.add_node("plan", create_plan)
    workflow.add_node("execute", execute_step)
    workflow.add_node("finalize", finalize_response)

    # Add edges
    workflow.set_entry_point("plan")
    workflow.add_edge("plan", "execute")
    workflow.add_conditional_edges(
        "execute",
        should_continue,
        {
            "continue": "execute",
            "finalize": "finalize"
        }
    )
    workflow.add_edge("finalize", END)

    return workflow.compile()


# Example usage
if __name__ == "__main__":
    agent = create_plan_execute_agent()

    initial_state = {
        "messages": [
            HumanMessage(content="Research climate change impacts and provide a summary with key findings")
        ],
        "task": "",
        "plan": [],
        "current_step": 0,
        "step_results": [],
        "final_response": ""
    }

    print("Plan-Execute Agent Example")
    print("=" * 50)

    result = agent.invoke(initial_state)

    print("\n📋 Task:")
    print(result["task"])

    print("\n📝 Execution Flow:")
    for msg in result["messages"]:
        if isinstance(msg, AIMessage):
            print(f"\n{msg.content}")

    print("\n" + "=" * 50)
    print("✅ Plan execution completed!")
