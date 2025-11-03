"""
Basic LangGraph Agent with LangSmith Tracing

This example demonstrates:
- Automatic tracing of LangGraph executions
- State management in LangGraph
- Integration with LangSmith for observability
"""
import config  # This loads environment variables
from typing import TypedDict, Annotated
from langgraph.graph import StateGraph, END
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage
from langsmith import traceable


# Define the state structure
class AgentState(TypedDict):
    messages: list
    user_input: str
    response: str
    step_count: int


# Define node functions
@traceable(name="process_input")
def process_input(state: AgentState) -> AgentState:
    """Process and validate user input"""
    print(f"Processing input: {state['user_input']}")
    state["step_count"] = state.get("step_count", 0) + 1
    return state


@traceable(name="generate_response")
def generate_response(state: AgentState) -> AgentState:
    """Generate response using LLM"""
    llm = ChatOpenAI(model="gpt-3.5-turbo", temperature=0.7)

    messages = [
        SystemMessage(content="You are a helpful AI assistant. Provide clear and concise answers."),
        HumanMessage(content=state["user_input"])
    ]

    response = llm.invoke(messages)
    state["response"] = response.content
    state["messages"] = messages + [response]
    state["step_count"] = state.get("step_count", 0) + 1

    print(f"Generated response: {response.content[:100]}...")
    return state


@traceable(name="finalize_output")
def finalize_output(state: AgentState) -> AgentState:
    """Finalize and format the output"""
    state["step_count"] = state.get("step_count", 0) + 1
    print(f"Finalized output in {state['step_count']} steps")
    return state


def create_basic_agent():
    """Create a basic LangGraph agent with tracing"""
    workflow = StateGraph(AgentState)

    # Add nodes
    workflow.add_node("process_input", process_input)
    workflow.add_node("generate_response", generate_response)
    workflow.add_node("finalize_output", finalize_output)

    # Define the flow
    workflow.set_entry_point("process_input")
    workflow.add_edge("process_input", "generate_response")
    workflow.add_edge("generate_response", "finalize_output")
    workflow.add_edge("finalize_output", END)

    # Compile the graph
    app = workflow.compile()
    return app


@traceable(name="run_basic_agent")
def main():
    """Main execution function"""
    print("=" * 60)
    print("Basic LangGraph Agent with LangSmith Tracing")
    print("=" * 60)

    # Create the agent
    agent = create_basic_agent()

    # Test queries
    test_queries = [
        "What is LangSmith and why is it useful?",
        "Explain the benefits of using LangGraph for building agents",
        "How does tracing help in debugging AI applications?"
    ]

    for query in test_queries:
        print(f"\n{'='*60}")
        print(f"Query: {query}")
        print(f"{'='*60}")

        # Run the agent
        result = agent.invoke({
            "user_input": query,
            "messages": [],
            "response": "",
            "step_count": 0
        })

        print(f"\nFinal Response:\n{result['response']}")
        print(f"\nTotal Steps: {result['step_count']}")

    print(f"\n{'='*60}")
    print("Check LangSmith dashboard for detailed traces!")
    print(f"Project: {config.LANGCHAIN_PROJECT}")
    print(f"{'='*60}")


if __name__ == "__main__":
    main()
