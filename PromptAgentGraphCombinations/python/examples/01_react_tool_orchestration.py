"""
Example 1: ReActPrompt + ReActAgent + ToolOrchestrationGraph

Purpose: Natural reasoning-action loop with tool orchestration
Use Case: Action-oriented assistants (search, calculator, data fetcher)

This implementation demonstrates:
- ReAct (Reasoning + Acting) pattern
- Tool calling with multiple tools
- State management in LangGraph
- Orchestration of tools based on agent decisions

Run: python examples/01_react_tool_orchestration.py
"""

import os
from datetime import datetime
from typing import Annotated, TypedDict
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.tools import tool
from langgraph.graph import StateGraph, END
from langgraph.graph.message import add_messages
from dotenv import load_dotenv

load_dotenv()

# ============================================================================
# LAYER 1: PROMPTS - ReAct Prompt Template
# ============================================================================

REACT_PROMPT = """You are a helpful AI assistant that can reason and take actions using tools.

Follow this pattern:
1. Thought: Think about what you need to do
2. Action: Choose a tool to use (if needed)
3. Observation: See the result of the action
4. Answer: Provide the final answer when you have enough information

Available tools:
- search: Search for information online
- calculator: Perform mathematical calculations
- get_current_time: Get the current time

Current conversation:
{messages}

Remember to think step by step and use tools when necessary."""


# ============================================================================
# LAYER 2: TOOLS - Tool Definitions
# ============================================================================

@tool
def search_tool(query: str) -> str:
    """Search for information online. Use this when you need current information or facts."""
    # Simulated search - in production, use Tavily, SerpAPI, etc.
    print(f"🔍 Searching for: {query}")

    simulated_results = {
        "weather": "The weather is sunny and 72°F",
        "capital of France": "Paris is the capital of France",
        "latest AI news": "Latest AI developments include advances in LLMs and multimodal models"
    }

    for key, result in simulated_results.items():
        if key.lower() in query.lower():
            return result

    return f'Search results for "{query}": No specific results found. Try being more specific.'


@tool
def calculator_tool(expression: str) -> str:
    """Perform mathematical calculations. Input should be a valid mathematical expression."""
    print(f"🧮 Calculating: {expression}")
    try:
        # Use eval carefully - in production use a proper math parser
        result = eval(expression, {"__builtins__": {}}, {})
        return f"The result of {expression} is {result}"
    except Exception as e:
        return f"Error calculating {expression}: {str(e)}"


@tool
def get_current_time_tool() -> str:
    """Get the current date and time."""
    print("⏰ Getting current time")
    return f"Current time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"


tools = [search_tool, calculator_tool, get_current_time_tool]


# ============================================================================
# LAYER 3: AGENT STATE - Define the state structure
# ============================================================================

class AgentState(TypedDict):
    """State for the ReAct agent."""
    messages: Annotated[list, add_messages]
    iterations: int
    max_iterations: int


# ============================================================================
# LAYER 4: AGENT NODES - ReAct Agent Implementation
# ============================================================================

def reasoning_node(state: AgentState) -> AgentState:
    """Agent reasoning node - decides what to do next."""
    print(f"\n💭 Reasoning Node - Iteration {state['iterations'] + 1}")

    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)
    llm_with_tools = llm.bind_tools(tools)

    messages = state["messages"]
    response = llm_with_tools.invoke(messages)

    print(f"🤖 Agent response: {response.content or 'Using tool'}")

    return {
        "messages": [response],
        "iterations": state["iterations"] + 1,
        "max_iterations": state["max_iterations"]
    }


def tool_execution_node(state: AgentState) -> AgentState:
    """Execute tools called by the agent."""
    print("\n🔧 Tool Execution Node")

    messages = state["messages"]
    last_message = messages[-1]

    tool_calls = getattr(last_message, "tool_calls", [])
    if not tool_calls:
        return state

    tool_results = []
    tool_map = {t.name: t for t in tools}

    for tool_call in tool_calls:
        tool_name = tool_call["name"]
        tool_args = tool_call["args"]

        if tool_name in tool_map:
            try:
                result = tool_map[tool_name].invoke(tool_args)
                tool_results.append({
                    "role": "tool",
                    "content": result,
                    "tool_call_id": tool_call["id"]
                })
                print(f"✅ {tool_name} result: {result}")
            except Exception as e:
                tool_results.append({
                    "role": "tool",
                    "content": f"Error: {str(e)}",
                    "tool_call_id": tool_call["id"]
                })
                print(f"❌ {tool_name} error: {str(e)}")

    return {
        "messages": tool_results,
        "iterations": state["iterations"],
        "max_iterations": state["max_iterations"]
    }


# ============================================================================
# LAYER 5: GRAPH - ToolOrchestrationGraph
# ============================================================================

def should_continue(state: AgentState) -> str:
    """Determine if the agent should continue or stop."""
    messages = state["messages"]
    last_message = messages[-1]

    # Stop if max iterations reached
    if state["iterations"] >= state["max_iterations"]:
        print("⚠️ Max iterations reached")
        return "end"

    # Continue if there are tool calls to execute
    if hasattr(last_message, "tool_calls") and last_message.tool_calls:
        return "tools"

    # End if assistant provided a final answer
    if last_message.content:
        return "end"

    return "continue"


def create_react_graph() -> StateGraph:
    """Create the ReAct agent graph."""
    workflow = StateGraph(AgentState)

    # Add nodes
    workflow.add_node("reasoning", reasoning_node)
    workflow.add_node("tools", tool_execution_node)

    # Set entry point
    workflow.set_entry_point("reasoning")

    # Add edges
    workflow.add_conditional_edges(
        "reasoning",
        should_continue,
        {
            "tools": "tools",
            "continue": "reasoning",
            "end": END
        }
    )

    workflow.add_edge("tools", "reasoning")

    return workflow.compile()


# ============================================================================
# EXAMPLE USAGE
# ============================================================================

def main():
    """Run the ReAct agent examples."""
    print("=" * 80)
    print("🚀 ReAct Agent with Tool Orchestration Example")
    print("=" * 80)

    graph = create_react_graph()

    queries = [
        "What is the capital of France?",
        "Calculate 25 * 47 + 120",
        "What time is it and what's 10 + 5?"
    ]

    for query in queries:
        print("\n" + "=" * 80)
        print(f"📝 User Query: {query}")
        print("=" * 80)

        initial_state = {
            "messages": [{"role": "user", "content": query}],
            "iterations": 0,
            "max_iterations": 5
        }

        result = graph.invoke(initial_state)

        print("\n📊 Final Result:")
        final_message = result["messages"][-1]
        print(final_message.content if hasattr(final_message, "content") else str(final_message))
        print()


if __name__ == "__main__":
    main()
