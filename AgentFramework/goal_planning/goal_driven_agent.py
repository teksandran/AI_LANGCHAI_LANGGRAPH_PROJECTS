"""
Goal-Driven Agent Implementation
Agent maintains explicit goals and subgoals, working systematically towards completion.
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
def execute_action(action: str) -> str:
    """Execute an action and return the result."""
    # Simulated action execution
    return f"Executed: {action} - [Simulated result]"


class GoalState(TypedDict):
    messages: Annotated[Sequence[BaseMessage], operator.add]
    main_goal: str
    goal_hierarchy: Dict[str, any]
    current_goal: str
    completed_goals: List[str]
    action_history: List[Dict[str, str]]
    iteration: int


def create_goal_driven_agent():
    """Create a Goal-Driven agent that works through goal hierarchies."""

    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.3)

    def decompose_goal(state: GoalState):
        """Break down the main goal into subgoals."""
        messages = state["messages"]
        main_goal = state.get("main_goal", "")

        if not main_goal:
            for msg in messages:
                if isinstance(msg, HumanMessage):
                    main_goal = msg.content
                    break

        system_prompt = SystemMessage(content="""You are a goal decomposition expert.

Break down the main goal into a hierarchical structure of subgoals.

Return JSON format:
{
    "main_goal": "...",
    "subgoals": [
        {
            "id": "g1",
            "description": "...",
            "dependencies": [],
            "status": "pending",
            "actions": ["action1", "action2"]
        }
    ]
}

Each subgoal should be:
- Specific and actionable
- Have clear completion criteria
- List dependencies on other subgoals
- Include concrete actions needed
""")

        decomposition_prompt = f"Decompose this goal into subgoals: {main_goal}"
        response = llm.invoke([system_prompt, HumanMessage(content=decomposition_prompt)])

        # Parse goal hierarchy
        try:
            content = response.content
            if "```json" in content:
                content = content.split("```json")[1].split("```")[0]
            elif "```" in content:
                content = content.split("```")[1].split("```")[0]

            goal_hierarchy = json.loads(content.strip())
        except:
            # Fallback structure
            goal_hierarchy = {
                "main_goal": main_goal,
                "subgoals": [
                    {
                        "id": "g1",
                        "description": main_goal,
                        "dependencies": [],
                        "status": "pending",
                        "actions": ["Complete the task"]
                    }
                ]
            }

        hierarchy_msg = AIMessage(
            content=f"🎯 Goal Hierarchy:\n{json.dumps(goal_hierarchy, indent=2)}"
        )

        return {
            "messages": [hierarchy_msg],
            "main_goal": main_goal,
            "goal_hierarchy": goal_hierarchy
        }

    def select_next_goal(state: GoalState):
        """Select the next goal to work on based on dependencies."""
        goal_hierarchy = state.get("goal_hierarchy", {})
        completed_goals = state.get("completed_goals", [])
        subgoals = goal_hierarchy.get("subgoals", [])

        # Find an actionable goal (dependencies met, not completed)
        for subgoal in subgoals:
            if subgoal["status"] == "pending":
                dependencies = subgoal.get("dependencies", [])
                if all(dep in completed_goals for dep in dependencies):
                    return {
                        "current_goal": subgoal["id"],
                        "messages": [
                            AIMessage(content=f"📍 Selected goal: {subgoal['id']} - {subgoal['description']}")
                        ]
                    }

        return {"current_goal": None, "messages": []}

    def work_on_goal(state: GoalState):
        """Execute actions for the current goal."""
        goal_hierarchy = state.get("goal_hierarchy", {})
        current_goal_id = state.get("current_goal", "")
        action_history = state.get("action_history", [])

        if not current_goal_id:
            return {"messages": []}

        # Find the current goal
        current_goal = None
        for subgoal in goal_hierarchy.get("subgoals", []):
            if subgoal["id"] == current_goal_id:
                current_goal = subgoal
                break

        if not current_goal:
            return {"messages": []}

        # Execute actions
        actions = current_goal.get("actions", [])
        results = []

        for action in actions:
            result = execute_action.invoke({"action": action})
            results.append(result)
            action_history.append({
                "goal": current_goal_id,
                "action": action,
                "result": result
            })

        # Update goal status
        current_goal["status"] = "completed"

        completed_goals = state.get("completed_goals", [])
        completed_goals.append(current_goal_id)

        actions_msg = AIMessage(
            content=f"✅ Completed {current_goal_id}:\n" + "\n".join([f"  - {r}" for r in results])
        )

        return {
            "messages": [actions_msg],
            "goal_hierarchy": goal_hierarchy,
            "completed_goals": completed_goals,
            "action_history": action_history,
            "iteration": state.get("iteration", 0) + 1
        }

    def check_completion(state: GoalState):
        """Check if all goals are completed."""
        goal_hierarchy = state.get("goal_hierarchy", {})
        subgoals = goal_hierarchy.get("subgoals", [])

        all_completed = all(sg["status"] == "completed" for sg in subgoals)

        if all_completed:
            return "end"

        if state.get("iteration", 0) >= 20:  # Safety limit
            return "end"

        return "continue"

    # Create the graph
    workflow = StateGraph(GoalState)

    # Add nodes
    workflow.add_node("decompose", decompose_goal)
    workflow.add_node("select_goal", select_next_goal)
    workflow.add_node("work", work_on_goal)

    # Add edges
    workflow.set_entry_point("decompose")
    workflow.add_edge("decompose", "select_goal")
    workflow.add_edge("select_goal", "work")
    workflow.add_conditional_edges(
        "work",
        check_completion,
        {
            "continue": "select_goal",
            "end": END
        }
    )

    return workflow.compile()


# Example usage
if __name__ == "__main__":
    agent = create_goal_driven_agent()

    initial_state = {
        "messages": [
            HumanMessage(content="Plan and prepare a dinner party for 8 people")
        ],
        "main_goal": "",
        "goal_hierarchy": {},
        "current_goal": "",
        "completed_goals": [],
        "action_history": [],
        "iteration": 0
    }

    print("Goal-Driven Agent Example")
    print("=" * 50)

    result = agent.invoke(initial_state)

    print("\n🎯 Main Goal:")
    print(result["main_goal"])

    print("\n📝 Execution Process:")
    for msg in result["messages"]:
        if isinstance(msg, AIMessage):
            print(f"\n{msg.content}")

    print("\n" + "=" * 50)
    print(f"✅ Completed {len(result['completed_goals'])} goals")
    print(f"📊 Executed {len(result['action_history'])} actions")
