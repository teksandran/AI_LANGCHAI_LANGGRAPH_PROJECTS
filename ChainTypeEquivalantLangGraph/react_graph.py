"""
ReAct (Reasoning + Acting) Graph Implementation
Implements the ReAct pattern: Reason -> Act -> Observe loop
"""

from typing import TypedDict, Annotated, Literal
from langgraph.graph import StateGraph, END
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage, SystemMessage
from langchain_openai import ChatOpenAI
from langchain_core.tools import tool
import operator
import json


# Define tools for the ReAct agent
@tool
def calculator(expression: str) -> str:
    """Evaluate a mathematical expression. Input should be a valid Python expression."""
    try:
        result = eval(expression, {"__builtins__": {}}, {})
        return f"Result: {result}"
    except Exception as e:
        return f"Error: {str(e)}"


@tool
def search(query: str) -> str:
    """Search for information. Returns mock search results."""
    # In a real implementation, this would call a real search API
    search_results = {
        "python": "Python is a high-level programming language known for its simplicity and readability.",
        "langgraph": "LangGraph is a library for building stateful, multi-actor applications with LLMs.",
        "react": "ReAct (Reasoning and Acting) combines reasoning traces and task-specific actions.",
        "weather": "Current weather: 72°F, partly cloudy with light winds."
    }

    query_lower = query.lower()
    for key, value in search_results.items():
        if key in query_lower:
            return value

    return f"Search results for '{query}': No specific information found. General web results available."


@tool
def get_current_date() -> str:
    """Get the current date and time."""
    from datetime import datetime
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


# ReAct State
class ReActState(TypedDict):
    """State for ReAct agent"""
    messages: Annotated[list[BaseMessage], operator.add]
    current_thought: str
    current_action: str
    observation: str
    iterations: int
    max_iterations: int
    final_answer: str


# ReAct Node Functions
def reason(state: ReActState) -> ReActState:
    """Reasoning step - LLM decides what to do next"""
    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)

    # Create reasoning prompt
    system_prompt = """You are a ReAct agent. Follow this pattern:

1. THOUGHT: Reason about the current situation and what you need to do
2. ACTION: Decide which action to take (use tools or provide final answer)

Available tools:
- calculator(expression): Evaluate math expressions
- search(query): Search for information
- get_current_date(): Get current date/time

Format your response as:
THOUGHT: [your reasoning]
ACTION: [tool_name(arguments)] OR ANSWER: [final answer if done]
"""

    messages = [SystemMessage(content=system_prompt)] + state.get("messages", [])

    # Get last observation if exists
    observation = state.get("observation", "")
    if observation:
        messages.append(HumanMessage(content=f"OBSERVATION: {observation}\n\nWhat's your next thought and action?"))
    else:
        messages.append(HumanMessage(content="Start reasoning about the task."))

    response = llm.invoke(messages)
    content = response.content

    # Parse thought and action
    thought = ""
    action = ""

    if "THOUGHT:" in content:
        thought = content.split("THOUGHT:")[1].split("ACTION:")[0].strip()
    if "ACTION:" in content:
        action = content.split("ACTION:")[1].strip()

    return {
        "messages": [AIMessage(content=content)],
        "current_thought": thought,
        "current_action": action,
        "observation": "",
        "iterations": state.get("iterations", 0),
        "max_iterations": state.get("max_iterations", 5),
        "final_answer": ""
    }


def act(state: ReActState) -> ReActState:
    """Action step - Execute the decided action"""
    action = state.get("current_action", "")
    observation = ""

    # Parse action and execute tool
    if action.startswith("calculator("):
        try:
            expr = action.split("calculator(")[1].rsplit(")", 1)[0]
            observation = calculator.invoke({"expression": expr})
        except Exception as e:
            observation = f"Error executing calculator: {str(e)}"

    elif action.startswith("search("):
        try:
            query = action.split("search(")[1].rsplit(")", 1)[0].strip('"\'')
            observation = search.invoke({"query": query})
        except Exception as e:
            observation = f"Error executing search: {str(e)}"

    elif action.startswith("get_current_date()"):
        observation = get_current_date.invoke({})

    elif action.startswith("ANSWER:"):
        # Final answer reached
        final_answer = action.replace("ANSWER:", "").strip()
        return {
            "messages": [AIMessage(content=f"Final Answer: {final_answer}")],
            "current_thought": state["current_thought"],
            "current_action": action,
            "observation": "",
            "iterations": state.get("iterations", 0) + 1,
            "max_iterations": state["max_iterations"],
            "final_answer": final_answer
        }

    else:
        observation = f"Unknown action: {action}"

    return {
        "messages": [AIMessage(content=f"Executed: {action}\nObservation: {observation}")],
        "current_thought": state["current_thought"],
        "current_action": action,
        "observation": observation,
        "iterations": state.get("iterations", 0) + 1,
        "max_iterations": state["max_iterations"],
        "final_answer": ""
    }


# Router function
def should_continue(state: ReActState) -> Literal["reason", "end"]:
    """Decide whether to continue the ReAct loop or end"""

    # Check if we have a final answer
    if state.get("final_answer", ""):
        return "end"

    # Check if we've hit max iterations
    if state.get("iterations", 0) >= state.get("max_iterations", 5):
        return "end"

    # Check if action indicates we're done
    action = state.get("current_action", "")
    if action.startswith("ANSWER:"):
        return "end"

    # Continue reasoning
    return "reason"


# Build ReAct Graph
def create_react_graph():
    """Create a ReAct agent graph"""

    workflow = StateGraph(ReActState)

    # Add nodes
    workflow.add_node("reason", reason)
    workflow.add_node("act", act)

    # Set entry point
    workflow.set_entry_point("reason")

    # Add edges
    workflow.add_edge("reason", "act")

    # Conditional edge to loop or end
    workflow.add_conditional_edges(
        "act",
        should_continue,
        {
            "reason": "reason",
            "end": END
        }
    )

    return workflow.compile()


# Advanced ReAct with tool selection
class AdvancedReActState(TypedDict):
    """Enhanced ReAct state with tool tracking"""
    messages: Annotated[list[BaseMessage], operator.add]
    task: str
    thoughts: list[str]
    actions: list[str]
    observations: list[str]
    tools_used: list[str]
    iterations: int
    max_iterations: int
    final_answer: str


def advanced_reason(state: AdvancedReActState) -> AdvancedReActState:
    """Advanced reasoning with better tool selection"""
    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)

    system_prompt = """You are an advanced ReAct agent with access to multiple tools.

Available Tools:
1. calculator(expression) - For mathematical calculations
2. search(query) - For finding information
3. get_current_date() - For current date/time

Previous iterations:
"""

    # Add context from previous iterations
    thoughts = state.get("thoughts", [])
    actions = state.get("actions", [])
    observations = state.get("observations", [])

    for i, (t, a, o) in enumerate(zip(thoughts, actions, observations)):
        system_prompt += f"\nIteration {i+1}:\n  Thought: {t}\n  Action: {a}\n  Observation: {o}"

    system_prompt += "\n\nProvide your next THOUGHT and ACTION, or provide ANSWER if you have enough information."

    messages = [
        SystemMessage(content=system_prompt),
        HumanMessage(content=f"Task: {state.get('task', '')}")
    ]

    response = llm.invoke(messages)
    content = response.content

    # Parse response
    thought = ""
    action = ""

    if "THOUGHT:" in content:
        thought = content.split("THOUGHT:")[1].split("ACTION:")[0].strip() if "ACTION:" in content else content.split("THOUGHT:")[1].strip()
    if "ACTION:" in content:
        action = content.split("ACTION:")[1].strip()
    if "ANSWER:" in content:
        action = content.split("ANSWER:")[1].strip()
        thought = "Ready to provide final answer"

    return {
        "messages": [AIMessage(content=content)],
        "task": state["task"],
        "thoughts": [thought],
        "actions": [action],
        "observations": [],
        "tools_used": state.get("tools_used", []),
        "iterations": state.get("iterations", 0),
        "max_iterations": state.get("max_iterations", 5),
        "final_answer": ""
    }


def advanced_act(state: AdvancedReActState) -> AdvancedReActState:
    """Advanced action execution with tracking"""
    actions = state.get("actions", [])
    if not actions:
        return state

    action = actions[-1]
    observation = ""
    tool_used = ""

    # Execute actions
    if "calculator(" in action:
        try:
            expr = action.split("calculator(")[1].rsplit(")", 1)[0]
            observation = calculator.invoke({"expression": expr})
            tool_used = "calculator"
        except Exception as e:
            observation = f"Error: {str(e)}"

    elif "search(" in action:
        try:
            query = action.split("search(")[1].rsplit(")", 1)[0].strip('"\'')
            observation = search.invoke({"query": query})
            tool_used = "search"
        except Exception as e:
            observation = f"Error: {str(e)}"

    elif "get_current_date()" in action:
        observation = get_current_date.invoke({})
        tool_used = "get_current_date"

    else:
        # Assume it's a final answer
        return {
            "messages": [AIMessage(content=f"Final Answer: {action}")],
            "task": state["task"],
            "thoughts": state["thoughts"],
            "actions": state["actions"],
            "observations": state.get("observations", []),
            "tools_used": state.get("tools_used", []),
            "iterations": state.get("iterations", 0) + 1,
            "max_iterations": state["max_iterations"],
            "final_answer": action
        }

    tools_used = state.get("tools_used", []) + [tool_used]

    return {
        "messages": [AIMessage(content=f"Tool: {tool_used}\nObservation: {observation}")],
        "task": state["task"],
        "thoughts": state["thoughts"],
        "actions": state["actions"],
        "observations": [observation],
        "tools_used": tools_used,
        "iterations": state.get("iterations", 0) + 1,
        "max_iterations": state["max_iterations"],
        "final_answer": ""
    }


def advanced_should_continue(state: AdvancedReActState) -> Literal["reason", "end"]:
    """Determine if advanced ReAct should continue"""
    if state.get("final_answer", ""):
        return "end"
    if state.get("iterations", 0) >= state.get("max_iterations", 5):
        return "end"
    return "reason"


def create_advanced_react_graph():
    """Create an advanced ReAct graph with better tracking"""
    workflow = StateGraph(AdvancedReActState)

    workflow.add_node("reason", advanced_reason)
    workflow.add_node("act", advanced_act)

    workflow.set_entry_point("reason")
    workflow.add_edge("reason", "act")

    workflow.add_conditional_edges(
        "act",
        advanced_should_continue,
        {
            "reason": "reason",
            "end": END
        }
    )

    return workflow.compile()


if __name__ == "__main__":
    print("ReAct Graph Examples\n")

    # Test basic ReAct
    print("1. Basic ReAct Agent:")
    print("-" * 50)
    react_graph = create_react_graph()

    initial_state = {
        "messages": [HumanMessage(content="What is 25 * 37?")],
        "current_thought": "",
        "current_action": "",
        "observation": "",
        "iterations": 0,
        "max_iterations": 5,
        "final_answer": ""
    }

    result = react_graph.invoke(initial_state)
    print(f"Final Answer: {result.get('final_answer', 'No answer provided')}")
    print(f"Iterations: {result['iterations']}")

    # Test advanced ReAct
    print("\n\n2. Advanced ReAct Agent:")
    print("-" * 50)
    advanced_graph = create_advanced_react_graph()

    advanced_state = {
        "messages": [HumanMessage(content="Find information about LangGraph and tell me what it is")],
        "task": "Find information about LangGraph and tell me what it is",
        "thoughts": [],
        "actions": [],
        "observations": [],
        "tools_used": [],
        "iterations": 0,
        "max_iterations": 5,
        "final_answer": ""
    }

    result = advanced_graph.invoke(advanced_state)
    print(f"Task: {result['task']}")
    print(f"Tools Used: {result.get('tools_used', [])}")
    print(f"Final Answer: {result.get('final_answer', 'No answer provided')}")
    print(f"Iterations: {result['iterations']}")
