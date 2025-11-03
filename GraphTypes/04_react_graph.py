"""
ReActGraph - Reasoning + Acting pattern (ReAct)
Demonstrates: Thought-Action-Observation loop, tool usage, iterative problem solving
"""

from typing import TypedDict, Literal
from langgraph.graph import StateGraph, END
import json

# Define state
class ReActState(TypedDict):
    question: str
    thought: str
    action: str
    action_input: str
    observation: str
    answer: str
    iterations: int
    max_iterations: int
    history: list[dict]

# Simulated tools
def calculator_tool(expression: str) -> str:
    """Simple calculator tool"""
    try:
        # Safe evaluation for demo purposes
        result = eval(expression, {"__builtins__": {}}, {})
        return f"Result: {result}"
    except Exception as e:
        return f"Error: {str(e)}"

def search_tool(query: str) -> str:
    """Simulated search tool"""
    # Simulated knowledge base
    knowledge = {
        "paris": "Paris is the capital of France, with a population of about 2.2 million in the city proper.",
        "python": "Python is a high-level programming language created by Guido van Rossum in 1991.",
        "climate": "Climate change refers to long-term shifts in temperatures and weather patterns.",
        "photosynthesis": "Photosynthesis is the process by which plants convert light energy into chemical energy."
    }

    query_lower = query.lower()
    for key, value in knowledge.items():
        if key in query_lower:
            return value

    return f"No information found for: {query}"

def wikipedia_tool(topic: str) -> str:
    """Simulated Wikipedia lookup"""
    return f"Wikipedia summary for '{topic}': [Simulated article content about {topic}]"

TOOLS = {
    "calculator": calculator_tool,
    "search": search_tool,
    "wikipedia": wikipedia_tool
}

# Node functions
def reasoning_node(state: ReActState) -> ReActState:
    """Generate reasoning/thought"""
    iteration = state["iterations"] + 1
    print(f"\n🤔 Iteration {iteration} - REASONING:")

    # Simulate reasoning based on question and history
    if iteration == 1:
        if any(op in state["question"] for op in ["+", "-", "*", "/", "calculate"]):
            thought = "I need to perform a calculation. I'll use the calculator tool."
            action = "calculator"
            # Extract the mathematical expression
            question = state["question"]
            for word in ["calculate", "what is", "compute"]:
                question = question.replace(word, "").strip()
            action_input = question.rstrip("?").strip()
        elif "capital" in state["question"].lower() or "population" in state["question"].lower():
            thought = "This is a factual question. I'll search for information."
            action = "search"
            action_input = state["question"]
        else:
            thought = "I'll search for general information about this topic."
            action = "search"
            action_input = state["question"]
    else:
        # Subsequent iterations
        if state["observation"] and "Error" not in state["observation"]:
            thought = "I have enough information to answer the question."
            action = "finish"
            action_input = state["observation"]
        else:
            thought = "Let me try a different approach."
            action = "search"
            action_input = state["question"]

    print(f"   Thought: {thought}")
    print(f"   Action: {action}")
    print(f"   Input: {action_input}")

    return {
        **state,
        "thought": thought,
        "action": action,
        "action_input": action_input,
        "iterations": iteration,
        "history": state.get("history", []) + [{
            "iteration": iteration,
            "thought": thought,
            "action": action,
            "action_input": action_input
        }]
    }

def action_node(state: ReActState) -> ReActState:
    """Execute action using tools"""
    print(f"\n🔧 ACTION: Executing {state['action']}")

    if state["action"] == "finish":
        return state

    # Execute the tool
    if state["action"] in TOOLS:
        observation = TOOLS[state["action"]](state["action_input"])
    else:
        observation = f"Unknown tool: {state['action']}"

    print(f"   👁️  Observation: {observation}")

    return {
        **state,
        "observation": observation,
        "history": state["history"][:-1] + [
            {**state["history"][-1], "observation": observation}
        ]
    }

def answer_node(state: ReActState) -> ReActState:
    """Generate final answer"""
    print(f"\n✅ ANSWER:")

    # Formulate answer based on observations
    answer = f"Based on my analysis: {state['observation']}"
    print(f"   {answer}")

    return {
        **state,
        "answer": answer
    }

# Routing functions
def should_continue(state: ReActState) -> Literal["continue", "finish"]:
    """Decide whether to continue reasoning or finish"""
    if state["action"] == "finish":
        return "finish"

    if state["iterations"] >= state["max_iterations"]:
        return "finish"

    return "continue"

# Build the graph
def create_react_graph() -> StateGraph:
    """Create ReAct graph"""
    workflow = StateGraph(ReActState)

    # Add nodes
    workflow.add_node("reasoning", reasoning_node)
    workflow.add_node("action", action_node)
    workflow.add_node("answer", answer_node)

    # Set entry point
    workflow.set_entry_point("reasoning")

    # Add edges
    workflow.add_edge("reasoning", "action")

    # Conditional routing
    workflow.add_conditional_edges(
        "action",
        should_continue,
        {
            "continue": "reasoning",
            "finish": "answer"
        }
    )

    workflow.add_edge("answer", END)

    return workflow.compile()

# Example usage
if __name__ == "__main__":
    print("=" * 60)
    print("ReActGraph Example - Reasoning + Acting Pattern")
    print("=" * 60)

    app = create_react_graph()

    # Test cases
    test_cases = [
        "What is 25 + 37?",
        "Tell me about Paris",
        "What is 15 * 8 + 20?",
    ]

    for i, question in enumerate(test_cases, 1):
        print(f"\n{'=' * 60}")
        print(f"Question {i}: {question}")
        print(f"{'=' * 60}")

        initial_state: ReActState = {
            "question": question,
            "thought": "",
            "action": "",
            "action_input": "",
            "observation": "",
            "answer": "",
            "iterations": 0,
            "max_iterations": 3,
            "history": []
        }

        final_state = app.invoke(initial_state)

        print(f"\n📊 Summary:")
        print(f"   Total iterations: {final_state['iterations']}")
        print(f"   Final answer: {final_state['answer']}")
