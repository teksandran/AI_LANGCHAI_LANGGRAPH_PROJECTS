"""
Router Multi-Agent System Implementation
Routes tasks to specialized agents based on task classification.
"""

from typing import TypedDict, Annotated, Sequence, Literal
from langchain_openai import ChatOpenAI
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage, SystemMessage
from langgraph.graph import StateGraph, END
import operator
import json
from dotenv import load_dotenv

load_dotenv()


class RouterState(TypedDict):
    messages: Annotated[Sequence[BaseMessage], operator.add]
    task: str
    task_type: str
    result: str


def create_router_agent():
    """Create a Router agent that routes tasks to specialized agents."""

    router_llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.2)
    specialist_llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.7)

    # Define specialized agents
    specialists = {
        "math": "Solves mathematical problems and calculations",
        "code": "Writes and debugs code",
        "creative": "Creates creative content like stories and ideas",
        "factual": "Provides factual information and explanations",
        "analysis": "Analyzes data and provides insights"
    }

    def router_node(state: RouterState):
        """Router classifies the task and routes to appropriate specialist."""
        messages = state["messages"]
        task = state.get("task", "")

        if not task:
            for msg in messages:
                if isinstance(msg, HumanMessage):
                    task = msg.content
                    break

        system_prompt = SystemMessage(content=f"""You are a task router that classifies tasks for specialized agents.

Available specialists:
{json.dumps(specialists, indent=2)}

Analyze the task and determine which specialist is most appropriate.

Respond with JSON:
{{
    "specialist": "specialist_name",
    "reasoning": "Why this specialist",
    "confidence": 0.0-1.0
}}
""")

        response = router_llm.invoke([system_prompt, HumanMessage(content=f"Task: {task}")])

        # Parse routing decision
        try:
            content = response.content
            if "```json" in content:
                content = content.split("```json")[1].split("```")[0]
            elif "```" in content:
                content = content.split("```")[1].split("```")[0]

            decision = json.loads(content.strip())
            task_type = decision.get("specialist", "factual")
            reasoning = decision.get("reasoning", "")
        except:
            # Fallback routing
            task_lower = task.lower()
            if any(word in task_lower for word in ["calculate", "solve", "math", "number"]):
                task_type = "math"
            elif any(word in task_lower for word in ["code", "program", "function", "debug"]):
                task_type = "code"
            elif any(word in task_lower for word in ["story", "creative", "imagine", "write"]):
                task_type = "creative"
            elif any(word in task_lower for word in ["analyze", "compare", "evaluate"]):
                task_type = "analysis"
            else:
                task_type = "factual"
            reasoning = "Fallback classification"

        router_msg = AIMessage(
            content=f"🔀 Router: Routing to '{task_type}' specialist\nReasoning: {reasoning}"
        )

        return {
            "messages": [router_msg],
            "task": task,
            "task_type": task_type
        }

    def math_specialist(state: RouterState):
        """Specialized agent for mathematical tasks."""
        task = state.get("task", "")

        system_prompt = SystemMessage(content="""You are a mathematics specialist.
Solve mathematical problems step-by-step with clear explanations.
Show your work and verify your answers.""")

        response = specialist_llm.invoke([system_prompt, HumanMessage(content=task)])

        result_msg = AIMessage(content=f"🔢 Math Specialist:\n{response.content}")

        return {
            "messages": [result_msg],
            "result": response.content
        }

    def code_specialist(state: RouterState):
        """Specialized agent for coding tasks."""
        task = state.get("task", "")

        system_prompt = SystemMessage(content="""You are a coding specialist.
Write clean, well-documented code with explanations.
Include error handling and best practices.""")

        response = specialist_llm.invoke([system_prompt, HumanMessage(content=task)])

        result_msg = AIMessage(content=f"💻 Code Specialist:\n{response.content}")

        return {
            "messages": [result_msg],
            "result": response.content
        }

    def creative_specialist(state: RouterState):
        """Specialized agent for creative tasks."""
        task = state.get("task", "")

        system_prompt = SystemMessage(content="""You are a creative writing specialist.
Create engaging, imaginative content with vivid descriptions.
Be original and expressive.""")

        response = specialist_llm.invoke([system_prompt, HumanMessage(content=task)])

        result_msg = AIMessage(content=f"🎨 Creative Specialist:\n{response.content}")

        return {
            "messages": [result_msg],
            "result": response.content
        }

    def factual_specialist(state: RouterState):
        """Specialized agent for factual information tasks."""
        task = state.get("task", "")

        system_prompt = SystemMessage(content="""You are a factual information specialist.
Provide accurate, well-researched information with context.
Be clear, concise, and informative.""")

        response = specialist_llm.invoke([system_prompt, HumanMessage(content=task)])

        result_msg = AIMessage(content=f"📚 Factual Specialist:\n{response.content}")

        return {
            "messages": [result_msg],
            "result": response.content
        }

    def analysis_specialist(state: RouterState):
        """Specialized agent for analysis tasks."""
        task = state.get("task", "")

        system_prompt = SystemMessage(content="""You are an analysis specialist.
Provide thorough analysis with evidence and reasoning.
Consider multiple perspectives and draw insights.""")

        response = specialist_llm.invoke([system_prompt, HumanMessage(content=task)])

        result_msg = AIMessage(content=f"📊 Analysis Specialist:\n{response.content}")

        return {
            "messages": [result_msg],
            "result": response.content
        }

    def route_to_specialist(state: RouterState) -> Literal["math", "code", "creative", "factual", "analysis"]:
        """Route to the appropriate specialist."""
        task_type = state.get("task_type", "factual")

        if task_type in specialists:
            return task_type

        return "factual"

    # Create the graph
    workflow = StateGraph(RouterState)

    # Add nodes
    workflow.add_node("router", router_node)
    workflow.add_node("math", math_specialist)
    workflow.add_node("code", code_specialist)
    workflow.add_node("creative", creative_specialist)
    workflow.add_node("factual", factual_specialist)
    workflow.add_node("analysis", analysis_specialist)

    # Add edges
    workflow.set_entry_point("router")

    # Router to specialists
    workflow.add_conditional_edges(
        "router",
        route_to_specialist,
        {
            "math": "math",
            "code": "code",
            "creative": "creative",
            "factual": "factual",
            "analysis": "analysis"
        }
    )

    # All specialists end
    for specialist in specialists.keys():
        workflow.add_edge(specialist, END)

    return workflow.compile()


# Example usage
if __name__ == "__main__":
    agent = create_router_agent()

    # Test different task types
    test_tasks = [
        "Calculate the compound interest on $10,000 at 5% for 3 years",
        "Write a Python function to find prime numbers",
        "Write a short story about a time traveler",
        "Explain how photosynthesis works",
        "Compare the advantages and disadvantages of remote work"
    ]

    print("Router Multi-Agent System Example")
    print("=" * 50)

    for i, task_text in enumerate(test_tasks, 1):
        print(f"\n\n{'='*50}")
        print(f"Test {i}: {task_text}")
        print('='*50)

        initial_state = {
            "messages": [HumanMessage(content=task_text)],
            "task": "",
            "task_type": "",
            "result": ""
        }

        result = agent.invoke(initial_state)

        for msg in result["messages"]:
            if isinstance(msg, AIMessage):
                print(f"\n{msg.content}")

        if i >= 2:  # Limit output for demo
            print("\n... (remaining tests omitted for brevity)")
            break
