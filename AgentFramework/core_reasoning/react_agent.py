"""
ReAct Agent Implementation
Reasoning + Acting pattern where the agent alternates between reasoning and taking actions.
"""

from typing import TypedDict, Annotated, Sequence
from langchain_openai import ChatOpenAI
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage, SystemMessage
from langchain_core.tools import tool
from langgraph.graph import StateGraph, END
from langgraph.prebuilt import ToolNode
import operator
import os
from dotenv import load_dotenv

load_dotenv()


# Define tools for the agent
@tool
def calculator(expression: str) -> str:
    """Evaluate a mathematical expression. Use this for calculations."""
    try:
        result = eval(expression)
        return str(result)
    except Exception as e:
        return f"Error: {str(e)}"


@tool
def search_wikipedia(query: str) -> str:
    """Search Wikipedia for information. Use this to get factual information."""
    # Simulated search - in production, use real Wikipedia API
    return f"Wikipedia search results for '{query}': [Simulated result - integrate with actual API]"


@tool
def get_current_weather(location: str) -> str:
    """Get the current weather for a location."""
    # Simulated weather - in production, use real weather API
    return f"Weather in {location}: Sunny, 72°F [Simulated result - integrate with actual API]"


# Define the agent state
class AgentState(TypedDict):
    messages: Annotated[Sequence[BaseMessage], operator.add]
    iterations: int


def create_react_agent():
    """Create a ReAct agent that reasons and acts iteratively."""

    # Initialize the LLM
    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)

    # Define available tools
    tools = [calculator, search_wikipedia, get_current_weather]
    llm_with_tools = llm.bind_tools(tools)

    # Define the reasoning node
    def reasoning_node(state: AgentState):
        """The agent reasons about what to do next."""
        messages = state["messages"]

        # Add system prompt for ReAct reasoning
        system_prompt = SystemMessage(content="""You are a helpful AI assistant using the ReAct (Reasoning + Acting) framework.

For each step:
1. THOUGHT: Think about what you need to do
2. ACTION: Choose and execute a tool if needed
3. OBSERVATION: Observe the result
4. Repeat until you can answer

When you have enough information, provide a final answer.""")

        if not any(isinstance(m, SystemMessage) for m in messages):
            messages = [system_prompt] + list(messages)

        response = llm_with_tools.invoke(messages)

        return {
            "messages": [response],
            "iterations": state.get("iterations", 0) + 1
        }

    # Define the decision node
    def should_continue(state: AgentState):
        """Determine if we should continue or end."""
        messages = state["messages"]
        last_message = messages[-1]

        # Check iteration limit
        if state.get("iterations", 0) >= 10:
            return "end"

        # If there are tool calls, continue to tools
        if hasattr(last_message, "tool_calls") and last_message.tool_calls:
            return "continue"

        # Otherwise end
        return "end"

    # Create the graph
    workflow = StateGraph(AgentState)

    # Add nodes
    workflow.add_node("reasoning", reasoning_node)
    workflow.add_node("tools", ToolNode(tools))

    # Add edges
    workflow.set_entry_point("reasoning")
    workflow.add_conditional_edges(
        "reasoning",
        should_continue,
        {
            "continue": "tools",
            "end": END
        }
    )
    workflow.add_edge("tools", "reasoning")

    return workflow.compile()


# Example usage
if __name__ == "__main__":
    agent = create_react_agent()

    # Test query
    initial_state = {
        "messages": [HumanMessage(content="What is 25 * 17 + 100?")],
        "iterations": 0
    }

    print("ReAct Agent Example")
    print("=" * 50)

    result = agent.invoke(initial_state)

    print("\n📝 Conversation Flow:")
    for msg in result["messages"]:
        if isinstance(msg, HumanMessage):
            print(f"\n👤 Human: {msg.content}")
        elif isinstance(msg, AIMessage):
            if hasattr(msg, "tool_calls") and msg.tool_calls:
                print(f"\n🤖 AI (calling tools): {msg.tool_calls}")
            else:
                print(f"\n🤖 AI: {msg.content}")
        else:
            print(f"\n🔧 Tool: {msg.content}")

    print(f"\n✅ Completed in {result['iterations']} iterations")
