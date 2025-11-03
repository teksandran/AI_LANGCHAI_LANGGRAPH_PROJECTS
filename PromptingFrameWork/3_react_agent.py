"""
ReAct (Reason + Act) Agent with LangGraph
==========================================
Demonstrates the ReAct prompting framework where the agent:
1. REASONS about what to do next
2. ACTS by using tools or providing answers
3. OBSERVES the results
4. Repeats until the task is complete

ReAct combines Chain-of-Thought reasoning with action-taking capabilities.
"""

from typing import TypedDict, Annotated, Sequence
from langchain_openai import ChatOpenAI
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage, SystemMessage, FunctionMessage
from langchain_core.tools import tool
from langgraph.graph import StateGraph, END
from langgraph.prebuilt import ToolNode
from langgraph.graph.message import add_messages
import operator
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


# ============================================================================
# DEFINE TOOLS (Actions the agent can take)
# ============================================================================

@tool
def calculator(expression: str) -> str:
    """
    Evaluates a mathematical expression and returns the result.

    Args:
        expression: A mathematical expression as a string (e.g., "2 + 2", "15 * 3")

    Returns:
        The result of the calculation as a string

    Example:
        calculator("10 + 5") -> "15"
    """
    try:
        # Safe evaluation of mathematical expressions
        result = eval(expression, {"__builtins__": {}}, {})
        return str(result)
    except Exception as e:
        return f"Error calculating: {str(e)}"


@tool
def search_knowledge_base(query: str) -> str:
    """
    Searches a knowledge base for information.

    Args:
        query: The search query

    Returns:
        Relevant information from the knowledge base
    """
    # Simulated knowledge base
    knowledge = {
        "python": "Python is a high-level, interpreted programming language known for its simplicity and readability. Created by Guido van Rossum in 1991.",
        "langchain": "LangChain is a framework for developing applications powered by language models. It provides tools for chaining together LLM calls, memory, and external tools.",
        "langgraph": "LangGraph is a library for building stateful, multi-actor applications with LLMs. It's built on top of LangChain and provides a graph-based approach to orchestrating agent workflows.",
        "react": "ReAct (Reasoning and Acting) is a prompting framework that combines chain-of-thought reasoning with action-taking in an interleaved manner.",
        "ai": "Artificial Intelligence (AI) is the simulation of human intelligence processes by machines, especially computer systems."
    }

    query_lower = query.lower()
    for key, value in knowledge.items():
        if key in query_lower:
            return value

    return f"No information found for: {query}"


@tool
def get_current_weather(location: str) -> str:
    """
    Gets the current weather for a location (simulated).

    Args:
        location: The city or location name

    Returns:
        Weather information for the location
    """
    # Simulated weather data
    weather_data = {
        "new york": "Sunny, 72°F (22°C), Light breeze",
        "london": "Cloudy, 60°F (15°C), Chance of rain",
        "tokyo": "Clear, 68°F (20°C), Moderate humidity",
        "paris": "Partly cloudy, 65°F (18°C), Light wind",
        "sydney": "Sunny, 75°F (24°C), Clear skies"
    }

    location_lower = location.lower()
    for city, weather in weather_data.items():
        if city in location_lower:
            return f"Weather in {location}: {weather}"

    return f"Weather data not available for {location}"


@tool
def get_word_count(text: str) -> str:
    """
    Counts the number of words in a text.

    Args:
        text: The text to count words in

    Returns:
        The word count as a string
    """
    words = text.split()
    return f"Word count: {len(words)}"


# ============================================================================
# DEFINE AGENT STATE
# ============================================================================

class AgentState(TypedDict):
    """
    The state of the ReAct agent.

    messages: The conversation history (automatically accumulates)
    """
    messages: Annotated[Sequence[BaseMessage], add_messages]


# ============================================================================
# CREATE THE ReAct AGENT GRAPH
# ============================================================================

def create_react_agent():
    """
    Creates a ReAct agent using LangGraph.

    The agent follows this cycle:
    1. REASON: Think about what to do next
    2. ACT: Call a tool or provide final answer
    3. OBSERVE: See the result of the action
    4. Repeat until done
    """

    # Initialize the LLM
    llm = ChatOpenAI(
        model="gpt-3.5-turbo",
        temperature=0
    )

    # Define available tools
    tools = [calculator, search_knowledge_base, get_current_weather, get_word_count]

    # Bind tools to the LLM
    llm_with_tools = llm.bind_tools(tools)

    # Define the reasoning/acting node
    def reasoning_and_acting_node(state: AgentState):
        """
        The agent reasons about what to do and decides whether to:
        - Use a tool (ACT)
        - Provide a final answer (END)
        """
        messages = state["messages"]

        # Add system message with ReAct instructions
        system_message = SystemMessage(content="""You are a helpful AI assistant using the ReAct (Reasoning + Acting) framework.

For each user query, follow this process:
1. REASON: Think step-by-step about how to answer the question
2. ACT: Decide if you need to use a tool or if you can answer directly
3. OBSERVE: After using a tool, analyze the result
4. Repeat if needed until you have enough information

When reasoning, be explicit about your thought process. For example:
"Thought: To answer this question, I need to first calculate X, then search for information about Y."

Available tools:
- calculator: For mathematical calculations
- search_knowledge_base: For searching information about topics
- get_current_weather: For weather information
- get_word_count: For counting words in text

Always provide clear, helpful final answers.""")

        # Call the LLM with tools
        response = llm_with_tools.invoke([system_message] + messages)

        return {"messages": [response]}

    # Define the decision function
    def should_continue(state: AgentState):
        """
        Determines if the agent should continue (use tools) or end (provide answer).
        """
        messages = state["messages"]
        last_message = messages[-1]

        # If there are tool calls, continue to tools
        if hasattr(last_message, 'tool_calls') and last_message.tool_calls:
            return "tools"
        # Otherwise, end
        return "end"

    # Create the graph
    workflow = StateGraph(AgentState)

    # Add nodes
    workflow.add_node("agent", reasoning_and_acting_node)
    workflow.add_node("tools", ToolNode(tools))

    # Set entry point
    workflow.set_entry_point("agent")

    # Add conditional edges
    workflow.add_conditional_edges(
        "agent",
        should_continue,
        {
            "tools": "tools",
            "end": END
        }
    )

    # After tools, always go back to agent
    workflow.add_edge("tools", "agent")

    # Compile the graph
    app = workflow.compile()

    return app


# ============================================================================
# EXAMPLE USAGE
# ============================================================================

def run_react_example():
    """
    Demonstrates the ReAct agent with various types of queries.
    """
    print("\n" + "="*70)
    print("ReAct AGENT (Reason + Act) - LangGraph Implementation")
    print("="*70 + "\n")

    # Create the agent
    agent = create_react_agent()

    # Example queries that require different types of reasoning and actions
    queries = [
        "What is 15 multiplied by 23, and then add 47 to the result?",

        "Can you tell me about LangChain and how many words are in your explanation?",

        "What's the weather like in Tokyo? Also, is it warmer there than in London?",

        "I need to know about Python programming. Then calculate how many years ago it was created (current year is 2025).",

        "Count the words in this sentence: 'The quick brown fox jumps over the lazy dog' and multiply that count by 5."
    ]

    for i, query in enumerate(queries, 1):
        print(f"\n{'='*70}")
        print(f"QUERY {i}: {query}")
        print('='*70 + "\n")

        # Run the agent
        result = agent.invoke(
            {"messages": [HumanMessage(content=query)]},
            {"recursion_limit": 20}
        )

        # Print the reasoning and action trace
        print("REASONING AND ACTION TRACE:")
        print("-" * 70)

        for msg in result["messages"]:
            if isinstance(msg, HumanMessage):
                print(f"\n👤 USER: {msg.content}")
            elif isinstance(msg, AIMessage):
                # Print reasoning/thought process
                if msg.content:
                    print(f"\n🤖 AGENT REASONING:\n{msg.content}")

                # Print tool calls (actions)
                if hasattr(msg, 'tool_calls') and msg.tool_calls:
                    print(f"\n⚡ ACTIONS TAKEN:")
                    for tool_call in msg.tool_calls:
                        print(f"  - Tool: {tool_call['name']}")
                        print(f"    Arguments: {tool_call['args']}")
            elif isinstance(msg, FunctionMessage) or (hasattr(msg, 'type') and msg.type == 'tool'):
                # Print tool results (observations)
                print(f"\n👁️ OBSERVATION:")
                print(f"  {msg.content}")

        print("\n" + "="*70)
        print("FINAL ANSWER:")
        print("-" * 70)
        final_message = result["messages"][-1]
        if isinstance(final_message, AIMessage):
            print(final_message.content)
        print("="*70 + "\n")


def interactive_react_agent():
    """
    Interactive mode for the ReAct agent.
    """
    print("\n" + "="*70)
    print("INTERACTIVE ReAct AGENT")
    print("="*70)
    print("\nAvailable tools:")
    print("  - calculator: Perform mathematical calculations")
    print("  - search_knowledge_base: Search for information")
    print("  - get_current_weather: Get weather information")
    print("  - get_word_count: Count words in text")
    print("\nType 'quit' to exit\n")

    agent = create_react_agent()

    while True:
        user_input = input("You: ").strip()

        if user_input.lower() in ['quit', 'exit', 'q']:
            print("\nGoodbye!\n")
            break

        if not user_input:
            continue

        print("\n" + "-"*70)

        try:
            result = agent.invoke(
                {"messages": [HumanMessage(content=user_input)]},
                {"recursion_limit": 20}
            )

            # Show the final answer
            final_message = result["messages"][-1]
            if isinstance(final_message, AIMessage):
                print(f"\nAgent: {final_message.content}\n")

        except Exception as e:
            print(f"\nError: {e}\n")


if __name__ == "__main__":
    print("\n" + "🤖 ReAct AGENT EXAMPLES (Reasoning + Acting)" + "\n")

    try:
        # Run demonstration examples
        run_react_example()

        # Uncomment to run interactive mode
        # print("\nStarting interactive mode...\n")
        # interactive_react_agent()

        print("\n" + "="*70)
        print("✅ ReAct agent examples completed successfully!")
        print("="*70)
        print("\nTo run in interactive mode, uncomment the interactive_react_agent() call")
        print("="*70 + "\n")

    except Exception as e:
        print(f"\n❌ Error: {e}")
        print("Make sure you have set your OPENAI_API_KEY in a .env file")
