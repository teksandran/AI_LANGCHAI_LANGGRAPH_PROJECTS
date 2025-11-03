"""
StateGraph Implementation with ConditionalEdge and RouterEdge
Demonstrates basic graph construction with conditional routing
"""

from typing import TypedDict, Annotated, Literal
from langgraph.graph import StateGraph, END
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage
from langchain_openai import ChatOpenAI
import operator


# Define State
class BasicState(TypedDict):
    messages: Annotated[list[BaseMessage], operator.add]
    current_step: str
    confidence: float
    next_action: str


# Node Functions
def input_processor(state: BasicState) -> BasicState:
    """Process initial input"""
    messages = state.get("messages", [])
    return {
        "messages": [AIMessage(content="Input processed")],
        "current_step": "processed",
        "confidence": 0.8,
        "next_action": "analyze"
    }


def analyzer(state: BasicState) -> BasicState:
    """Analyze the processed input"""
    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)
    messages = state.get("messages", [])

    analysis_prompt = HumanMessage(
        content="Analyze this input and determine if it's a question, command, or statement."
    )

    response = llm.invoke([analysis_prompt] + list(messages))

    # Determine next action based on content
    content = response.content.lower()
    if "question" in content:
        next_action = "question_handler"
    elif "command" in content:
        next_action = "command_handler"
    else:
        next_action = "statement_handler"

    return {
        "messages": [response],
        "current_step": "analyzed",
        "confidence": 0.9,
        "next_action": next_action
    }


def question_handler(state: BasicState) -> BasicState:
    """Handle questions"""
    return {
        "messages": [AIMessage(content="This is a question. Providing answer...")],
        "current_step": "question_handled",
        "confidence": 0.95,
        "next_action": "end"
    }


def command_handler(state: BasicState) -> BasicState:
    """Handle commands"""
    return {
        "messages": [AIMessage(content="This is a command. Executing action...")],
        "current_step": "command_handled",
        "confidence": 0.95,
        "next_action": "end"
    }


def statement_handler(state: BasicState) -> BasicState:
    """Handle statements"""
    return {
        "messages": [AIMessage(content="This is a statement. Acknowledging...")],
        "current_step": "statement_handled",
        "confidence": 0.95,
        "next_action": "end"
    }


# Conditional Edge Functions (Router Functions)
def route_after_analysis(state: BasicState) -> Literal["question_handler", "command_handler", "statement_handler"]:
    """Route based on analysis results"""
    next_action = state.get("next_action", "statement_handler")
    return next_action


def should_continue(state: BasicState) -> Literal["analyzer", "end"]:
    """Decide whether to continue or end"""
    confidence = state.get("confidence", 0)
    if confidence < 0.7:
        return "analyzer"
    return "end"


# Build the StateGraph
def create_state_graph():
    """Create and return a StateGraph with conditional routing"""

    workflow = StateGraph(BasicState)

    # Add nodes
    workflow.add_node("input_processor", input_processor)
    workflow.add_node("analyzer", analyzer)
    workflow.add_node("question_handler", question_handler)
    workflow.add_node("command_handler", command_handler)
    workflow.add_node("statement_handler", statement_handler)

    # Set entry point
    workflow.set_entry_point("input_processor")

    # Add edges
    workflow.add_edge("input_processor", "analyzer")

    # Add conditional edge (RouterEdge) - routes to different handlers
    workflow.add_conditional_edges(
        "analyzer",
        route_after_analysis,
        {
            "question_handler": "question_handler",
            "command_handler": "command_handler",
            "statement_handler": "statement_handler"
        }
    )

    # All handlers go to END
    workflow.add_edge("question_handler", END)
    workflow.add_edge("command_handler", END)
    workflow.add_edge("statement_handler", END)

    return workflow.compile()


# Example with more complex conditional routing
def create_advanced_router_graph():
    """Create a graph with multiple conditional edges"""

    class RouterState(TypedDict):
        messages: Annotated[list[BaseMessage], operator.add]
        category: str
        priority: str
        complexity: int

    def categorize(state: RouterState) -> RouterState:
        """Categorize input"""
        return {
            "messages": [AIMessage(content="Categorized")],
            "category": "technical",
            "priority": "high",
            "complexity": 7
        }

    def route_by_priority(state: RouterState) -> Literal["high_priority", "low_priority"]:
        """Route based on priority"""
        priority = state.get("priority", "low")
        return "high_priority" if priority == "high" else "low_priority"

    def route_by_complexity(state: RouterState) -> Literal["simple", "complex", "expert"]:
        """Route based on complexity"""
        complexity = state.get("complexity", 0)
        if complexity <= 3:
            return "simple"
        elif complexity <= 7:
            return "complex"
        else:
            return "expert"

    def high_priority(state: RouterState) -> RouterState:
        return {"messages": [AIMessage(content="High priority path")], "category": state["category"], "priority": state["priority"], "complexity": state["complexity"]}

    def low_priority(state: RouterState) -> RouterState:
        return {"messages": [AIMessage(content="Low priority path")], "category": state["category"], "priority": state["priority"], "complexity": state["complexity"]}

    def simple_handler(state: RouterState) -> RouterState:
        return {"messages": [AIMessage(content="Simple task handled")], "category": state["category"], "priority": state["priority"], "complexity": state["complexity"]}

    def complex_handler(state: RouterState) -> RouterState:
        return {"messages": [AIMessage(content="Complex task handled")], "category": state["category"], "priority": state["priority"], "complexity": state["complexity"]}

    def expert_handler(state: RouterState) -> RouterState:
        return {"messages": [AIMessage(content="Expert task handled")], "category": state["category"], "priority": state["priority"], "complexity": state["complexity"]}

    workflow = StateGraph(RouterState)

    # Add nodes
    workflow.add_node("categorize", categorize)
    workflow.add_node("high_priority", high_priority)
    workflow.add_node("low_priority", low_priority)
    workflow.add_node("simple", simple_handler)
    workflow.add_node("complex", complex_handler)
    workflow.add_node("expert", expert_handler)

    workflow.set_entry_point("categorize")

    # First router: by priority
    workflow.add_conditional_edges(
        "categorize",
        route_by_priority,
        {
            "high_priority": "high_priority",
            "low_priority": "low_priority"
        }
    )

    # Second router: by complexity (from both priority paths)
    workflow.add_conditional_edges(
        "high_priority",
        route_by_complexity,
        {
            "simple": "simple",
            "complex": "complex",
            "expert": "expert"
        }
    )

    workflow.add_conditional_edges(
        "low_priority",
        route_by_complexity,
        {
            "simple": "simple",
            "complex": "complex",
            "expert": "expert"
        }
    )

    # All handlers end
    workflow.add_edge("simple", END)
    workflow.add_edge("complex", END)
    workflow.add_edge("expert", END)

    return workflow.compile()


if __name__ == "__main__":
    # Test the basic state graph
    print("Creating Basic StateGraph with Conditional Routing...")
    graph = create_state_graph()

    initial_state = {
        "messages": [HumanMessage(content="What is the weather today?")],
        "current_step": "start",
        "confidence": 0.0,
        "next_action": ""
    }

    result = graph.invoke(initial_state)
    print("\nBasic Graph Result:")
    for msg in result["messages"]:
        print(f"  {msg.content}")

    # Test advanced router graph
    print("\n\nCreating Advanced Router Graph...")
    advanced_graph = create_advanced_router_graph()

    advanced_state = {
        "messages": [HumanMessage(content="Complex technical issue")],
        "category": "",
        "priority": "",
        "complexity": 0
    }

    result = advanced_graph.invoke(advanced_state)
    print("\nAdvanced Router Result:")
    print(f"  Category: {result['category']}")
    print(f"  Priority: {result['priority']}")
    print(f"  Complexity: {result['complexity']}")
    for msg in result["messages"]:
        print(f"  {msg.content}")
