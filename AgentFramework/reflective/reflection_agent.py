"""
Reflection Agent Implementation
Agent generates initial response, then reflects on it and improves iteratively.
"""

from typing import TypedDict, Annotated, Sequence
from langchain_openai import ChatOpenAI
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage, SystemMessage
from langgraph.graph import StateGraph, END
import operator
from dotenv import load_dotenv

load_dotenv()


class ReflectionState(TypedDict):
    messages: Annotated[Sequence[BaseMessage], operator.add]
    task: str
    current_response: str
    reflections: list
    iteration: int
    max_iterations: int


def create_reflection_agent(max_iterations: int = 3):
    """Create a Reflection agent that iteratively improves its responses."""

    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.7)

    def generate_response(state: ReflectionState):
        """Generate initial or improved response."""
        messages = state["messages"]
        task = state.get("task", "")
        iteration = state.get("iteration", 0)

        if not task:
            for msg in messages:
                if isinstance(msg, HumanMessage):
                    task = msg.content
                    break

        if iteration == 0:
            # Initial generation
            system_prompt = SystemMessage(content="""You are a helpful AI assistant.
Provide a thoughtful response to the user's request.""")

            response = llm.invoke([system_prompt, HumanMessage(content=task)])
        else:
            # Improved generation based on reflection
            last_reflection = state.get("reflections", [])[-1] if state.get("reflections") else ""

            system_prompt = SystemMessage(content="""You are improving your previous response based on reflection.

Previous response: {prev_response}

Reflection feedback: {reflection}

Provide an improved response that addresses the feedback.""")

            prompt = system_prompt.content.format(
                prev_response=state.get("current_response", ""),
                reflection=last_reflection
            )

            response = llm.invoke([SystemMessage(content=prompt), HumanMessage(content=task)])

        return {
            "messages": [response],
            "task": task,
            "current_response": response.content,
            "iteration": iteration + 1
        }

    def reflect_on_response(state: ReflectionState):
        """Reflect on the current response and suggest improvements."""
        current_response = state.get("current_response", "")
        task = state.get("task", "")

        system_prompt = SystemMessage(content="""You are a critical reviewer evaluating an AI response.

Analyze the response and provide constructive feedback on:
1. Accuracy and completeness
2. Clarity and organization
3. Potential improvements
4. Missing information

Be specific and actionable in your feedback.""")

        reflection_prompt = f"""Task: {task}

Response to review:
{current_response}

Provide detailed feedback:"""

        reflection = llm.invoke([system_prompt, HumanMessage(content=reflection_prompt)])

        reflections = state.get("reflections", [])
        reflections.append(reflection.content)

        return {
            "messages": [AIMessage(content=f"🔍 Reflection:\n{reflection.content}")],
            "reflections": reflections
        }

    def should_continue(state: ReflectionState):
        """Determine if we should continue reflecting."""
        iteration = state.get("iteration", 0)
        max_iterations = state.get("max_iterations", 3)

        if iteration >= max_iterations:
            return "end"

        return "continue"

    # Create the graph
    workflow = StateGraph(ReflectionState)

    # Add nodes
    workflow.add_node("generate", generate_response)
    workflow.add_node("reflect", reflect_on_response)

    # Add edges
    workflow.set_entry_point("generate")
    workflow.add_conditional_edges(
        "generate",
        should_continue,
        {
            "continue": "reflect",
            "end": END
        }
    )
    workflow.add_edge("reflect", "generate")

    return workflow.compile()


# Example usage
if __name__ == "__main__":
    agent = create_reflection_agent(max_iterations=2)

    initial_state = {
        "messages": [
            HumanMessage(content="Explain quantum computing in simple terms")
        ],
        "task": "",
        "current_response": "",
        "reflections": [],
        "iteration": 0,
        "max_iterations": 2
    }

    print("Reflection Agent Example")
    print("=" * 50)

    result = agent.invoke(initial_state)

    print("\n📋 Task:")
    print(result["task"])

    print("\n📝 Response Evolution:")
    iteration = 0
    for msg in result["messages"]:
        if isinstance(msg, AIMessage):
            if "🔍 Reflection:" in msg.content:
                print(f"\n{msg.content}")
            else:
                iteration += 1
                print(f"\n💡 Response v{iteration}:")
                print(msg.content)

    print("\n" + "=" * 50)
    print(f"✅ Final response after {result['iteration']} iterations")
