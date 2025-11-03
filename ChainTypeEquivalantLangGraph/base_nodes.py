"""
Base Node Types for LangGraph Advanced Constructs
Implements: LLMNode, ToolNode, PromptNode
"""

from typing import TypedDict, Annotated, Sequence, Literal
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage, SystemMessage
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI
from langchain_core.tools import tool
import operator


# Base State Type
class GraphState(TypedDict):
    """Base state for all graphs"""
    messages: Annotated[Sequence[BaseMessage], operator.add]
    next: str
    iterations: int


# LLM Node - Node that uses an LLM to process state
def create_llm_node(model_name: str = "gpt-4o-mini", temperature: float = 0.7):
    """Factory function to create an LLM node"""
    llm = ChatOpenAI(model=model_name, temperature=temperature)

    def llm_node(state: GraphState) -> GraphState:
        """Process state using LLM"""
        messages = state.get("messages", [])
        response = llm.invoke(messages)

        return {
            "messages": [response],
            "next": "continue",
            "iterations": state.get("iterations", 0) + 1
        }

    return llm_node


# Prompt Node - Node that formats prompts
def create_prompt_node(template: str, system_message: str = None):
    """Factory function to create a prompt node"""

    def prompt_node(state: GraphState) -> GraphState:
        """Format prompt and add to messages"""
        messages = state.get("messages", [])

        # Add system message if provided
        formatted_messages = []
        if system_message:
            formatted_messages.append(SystemMessage(content=system_message))

        # Format the user message with template
        if messages:
            last_message = messages[-1]
            formatted_content = template.format(content=last_message.content)
            formatted_messages.append(HumanMessage(content=formatted_content))

        return {
            "messages": formatted_messages,
            "next": "continue",
            "iterations": state.get("iterations", 0)
        }

    return prompt_node


# Tool Node - Node that executes tools
@tool
def calculator(expression: str) -> str:
    """Evaluate a mathematical expression"""
    try:
        result = eval(expression)
        return f"Result: {result}"
    except Exception as e:
        return f"Error: {str(e)}"


@tool
def search_tool(query: str) -> str:
    """Simulate a search tool"""
    return f"Search results for '{query}': Mock result data..."


@tool
def code_executor(code: str) -> str:
    """Execute Python code safely (simulated)"""
    return f"Executed code: {code[:50]}... Output: Mock execution result"


def create_tool_node(tools: list):
    """Factory function to create a tool node"""

    def tool_node(state: GraphState) -> GraphState:
        """Execute tools based on state"""
        messages = state.get("messages", [])

        # Check if last message has tool calls
        if messages and hasattr(messages[-1], 'tool_calls'):
            tool_calls = messages[-1].tool_calls
            tool_responses = []

            for tool_call in tool_calls:
                tool_name = tool_call.get("name")
                tool_args = tool_call.get("args", {})

                # Find and execute the tool
                for tool in tools:
                    if tool.name == tool_name:
                        result = tool.invoke(tool_args)
                        tool_responses.append(
                            AIMessage(content=f"Tool {tool_name}: {result}")
                        )
                        break

            return {
                "messages": tool_responses,
                "next": "continue",
                "iterations": state.get("iterations", 0)
            }

        return {
            "messages": [],
            "next": "end",
            "iterations": state.get("iterations", 0)
        }

    return tool_node


# Utility function to create a simple processing node
def create_processing_node(name: str, process_func):
    """Create a generic processing node"""

    def processing_node(state: GraphState) -> GraphState:
        """Process state with custom function"""
        messages = state.get("messages", [])
        result = process_func(messages)

        return {
            "messages": [AIMessage(content=result)],
            "next": "continue",
            "iterations": state.get("iterations", 0) + 1
        }

    return processing_node


if __name__ == "__main__":
    # Example usage
    print("Base Nodes Module Loaded")
    print(f"Available tools: {[calculator.name, search_tool.name, code_executor.name]}")
