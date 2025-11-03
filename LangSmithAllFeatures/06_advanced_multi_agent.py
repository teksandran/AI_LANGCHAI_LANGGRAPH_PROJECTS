"""
Advanced Multi-Agent Workflow with LangSmith

This example demonstrates:
- Complex multi-agent system using LangGraph
- Agent coordination and communication
- Full LangSmith tracing of multi-agent interactions
- Conditional routing between agents
- State management across multiple agents
"""
import config
from typing import TypedDict, Literal, Annotated
from langgraph.graph import StateGraph, END
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage, AIMessage
from langsmith import traceable, Client
import operator


# Initialize client
client = Client()


# Define the shared state for all agents
class MultiAgentState(TypedDict):
    task: str
    current_agent: str
    messages: Annotated[list, operator.add]
    research_data: str
    analysis_result: str
    final_report: str
    iteration: int
    max_iterations: int


# Define individual agents
@traceable(name="coordinator_agent")
def coordinator_agent(state: MultiAgentState) -> MultiAgentState:
    """Coordinator agent that decides which agent to call next"""
    llm = ChatOpenAI(model="gpt-3.5-turbo", temperature=0)

    system_message = """You are a coordinator agent. Analyze the task and decide what needs to be done.
    Determine if we need:
    - 'research': To gather information
    - 'analysis': To analyze data
    - 'writing': To write the final report
    - 'complete': If the task is done

    Respond with only ONE word: research, analysis, writing, or complete"""

    messages = [
        SystemMessage(content=system_message),
        HumanMessage(content=f"Task: {state['task']}\nCurrent iteration: {state['iteration']}")
    ]

    response = llm.invoke(messages)
    next_step = response.content.strip().lower()

    state["messages"].append(AIMessage(content=f"Coordinator: Next step is {next_step}"))
    state["current_agent"] = next_step
    state["iteration"] += 1

    print(f"  🎯 Coordinator: Routing to {next_step} agent")

    return state


@traceable(name="researcher_agent")
def researcher_agent(state: MultiAgentState) -> MultiAgentState:
    """Researcher agent that gathers information"""
    llm = ChatOpenAI(model="gpt-3.5-turbo", temperature=0.7)

    system_message = """You are a research agent. Your job is to gather and compile relevant information.
    Provide comprehensive research data on the given topic."""

    messages = [
        SystemMessage(content=system_message),
        HumanMessage(content=f"Research topic: {state['task']}")
    ]

    response = llm.invoke(messages)
    state["research_data"] = response.content
    state["messages"].append(AIMessage(content=f"Researcher: Completed research"))

    print(f"  📚 Researcher: Gathered data ({len(response.content)} chars)")

    return state


@traceable(name="analyst_agent")
def analyst_agent(state: MultiAgentState) -> MultiAgentState:
    """Analyst agent that analyzes research data"""
    llm = ChatOpenAI(model="gpt-3.5-turbo", temperature=0.5)

    system_message = """You are an analyst agent. Analyze the research data and extract key insights,
    patterns, and important findings."""

    messages = [
        SystemMessage(content=system_message),
        HumanMessage(content=f"Task: {state['task']}\n\nResearch Data:\n{state['research_data']}")
    ]

    response = llm.invoke(messages)
    state["analysis_result"] = response.content
    state["messages"].append(AIMessage(content=f"Analyst: Completed analysis"))

    print(f"  🔬 Analyst: Generated analysis ({len(response.content)} chars)")

    return state


@traceable(name="writer_agent")
def writer_agent(state: MultiAgentState) -> MultiAgentState:
    """Writer agent that creates the final report"""
    llm = ChatOpenAI(model="gpt-3.5-turbo", temperature=0.7)

    system_message = """You are a writer agent. Create a well-structured, comprehensive report
    based on the research and analysis provided."""

    content = f"""Task: {state['task']}

Research Data:
{state['research_data']}

Analysis:
{state['analysis_result']}

Write a comprehensive report."""

    messages = [
        SystemMessage(content=system_message),
        HumanMessage(content=content)
    ]

    response = llm.invoke(messages)
    state["final_report"] = response.content
    state["messages"].append(AIMessage(content=f"Writer: Completed report"))

    print(f"  ✍️  Writer: Generated report ({len(response.content)} chars)")

    return state


def route_to_agent(state: MultiAgentState) -> Literal["researcher", "analyst", "writer", "complete"]:
    """Router function to determine next agent"""
    if state["iteration"] >= state["max_iterations"]:
        return "complete"

    current = state["current_agent"]

    if current == "research":
        return "researcher"
    elif current == "analysis":
        return "analyst"
    elif current == "writing":
        return "writer"
    else:
        return "complete"


def create_multi_agent_system():
    """Create the multi-agent workflow"""
    workflow = StateGraph(MultiAgentState)

    # Add all agent nodes
    workflow.add_node("coordinator", coordinator_agent)
    workflow.add_node("researcher", researcher_agent)
    workflow.add_node("analyst", analyst_agent)
    workflow.add_node("writer", writer_agent)

    # Set entry point
    workflow.set_entry_point("coordinator")

    # Add conditional routing from coordinator
    workflow.add_conditional_edges(
        "coordinator",
        route_to_agent,
        {
            "researcher": "researcher",
            "analyst": "analyst",
            "writer": "writer",
            "complete": END
        }
    )

    # Return to coordinator after each agent
    workflow.add_edge("researcher", "coordinator")
    workflow.add_edge("analyst", "coordinator")
    workflow.add_edge("writer", "coordinator")

    return workflow.compile()


@traceable(name="multi_agent_research_task")
def run_multi_agent_task(task: str) -> dict:
    """Run a complete multi-agent task"""
    print(f"\n{'='*60}")
    print(f"Starting Multi-Agent Task")
    print(f"{'='*60}")
    print(f"Task: {task}\n")

    # Create the system
    system = create_multi_agent_system()

    # Initialize state
    initial_state = {
        "task": task,
        "current_agent": "",
        "messages": [],
        "research_data": "",
        "analysis_result": "",
        "final_report": "",
        "iteration": 0,
        "max_iterations": 10
    }

    # Run the system
    result = system.invoke(initial_state)

    print(f"\n{'='*60}")
    print(f"Task Completed in {result['iteration']} iterations")
    print(f"{'='*60}")

    return result


# Simpler multi-agent example with tools
@traceable(name="simple_multi_agent")
def simple_multi_agent_example():
    """Simpler example of multi-agent collaboration"""
    print("\n" + "=" * 60)
    print("Simple Multi-Agent Collaboration")
    print("=" * 60)

    class SimpleState(TypedDict):
        question: str
        answer: str
        review: str
        final_answer: str

    @traceable(name="answerer")
    def answerer(state: SimpleState) -> SimpleState:
        """Agent that answers questions"""
        llm = ChatOpenAI(model="gpt-3.5-turbo", temperature=0.7)
        response = llm.invoke([HumanMessage(content=state["question"])])
        state["answer"] = response.content
        print(f"  💬 Answerer: Generated answer")
        return state

    @traceable(name="reviewer")
    def reviewer(state: SimpleState) -> SimpleState:
        """Agent that reviews and improves answers"""
        llm = ChatOpenAI(model="gpt-3.5-turbo", temperature=0.5)
        prompt = f"""Review this answer and suggest improvements:

Question: {state['question']}
Answer: {state['answer']}

Provide a reviewed and improved version."""
        response = llm.invoke([HumanMessage(content=prompt)])
        state["review"] = response.content
        state["final_answer"] = response.content
        print(f"  ✅ Reviewer: Reviewed answer")
        return state

    # Create workflow
    workflow = StateGraph(SimpleState)
    workflow.add_node("answerer", answerer)
    workflow.add_node("reviewer", reviewer)
    workflow.set_entry_point("answerer")
    workflow.add_edge("answerer", "reviewer")
    workflow.add_edge("reviewer", END)

    app = workflow.compile()

    # Test questions
    questions = [
        "What is artificial intelligence?",
        "How do neural networks learn?",
        "Explain the difference between supervised and unsupervised learning"
    ]

    for question in questions:
        print(f"\n{'='*60}")
        print(f"Question: {question}")
        print(f"{'='*60}")

        result = app.invoke({
            "question": question,
            "answer": "",
            "review": "",
            "final_answer": ""
        })

        print(f"\n📝 Initial Answer:")
        print(f"{result['answer'][:200]}...")
        print(f"\n✨ Reviewed Answer:")
        print(f"{result['final_answer'][:200]}...")


# Parallel agent execution example
@traceable(name="parallel_agents")
def parallel_agents_example():
    """Example of parallel agent execution"""
    print("\n" + "=" * 60)
    print("Parallel Agent Execution")
    print("=" * 60)

    class ParallelState(TypedDict):
        topic: str
        technical_analysis: str
        business_analysis: str
        creative_analysis: str
        combined_report: str

    @traceable(name="technical_analyst")
    def technical_analyst(state: ParallelState) -> ParallelState:
        """Technical perspective"""
        llm = ChatOpenAI(model="gpt-3.5-turbo", temperature=0.5)
        prompt = f"Provide a technical analysis of: {state['topic']}"
        response = llm.invoke([HumanMessage(content=prompt)])
        state["technical_analysis"] = response.content
        print(f"  🔧 Technical Analyst: Done")
        return state

    @traceable(name="business_analyst")
    def business_analyst(state: ParallelState) -> ParallelState:
        """Business perspective"""
        llm = ChatOpenAI(model="gpt-3.5-turbo", temperature=0.5)
        prompt = f"Provide a business analysis of: {state['topic']}"
        response = llm.invoke([HumanMessage(content=prompt)])
        state["business_analysis"] = response.content
        print(f"  💼 Business Analyst: Done")
        return state

    @traceable(name="creative_analyst")
    def creative_analyst(state: ParallelState) -> ParallelState:
        """Creative perspective"""
        llm = ChatOpenAI(model="gpt-3.5-turbo", temperature=0.8)
        prompt = f"Provide a creative analysis of: {state['topic']}"
        response = llm.invoke([HumanMessage(content=prompt)])
        state["creative_analysis"] = response.content
        print(f"  🎨 Creative Analyst: Done")
        return state

    @traceable(name="synthesizer")
    def synthesizer(state: ParallelState) -> ParallelState:
        """Combine all analyses"""
        llm = ChatOpenAI(model="gpt-3.5-turbo", temperature=0.6)
        prompt = f"""Synthesize these analyses into a cohesive report:

Technical: {state['technical_analysis']}

Business: {state['business_analysis']}

Creative: {state['creative_analysis']}"""

        response = llm.invoke([HumanMessage(content=prompt)])
        state["combined_report"] = response.content
        print(f"  🔄 Synthesizer: Combined all analyses")
        return state

    # Create workflow with parallel execution
    workflow = StateGraph(ParallelState)

    workflow.add_node("technical", technical_analyst)
    workflow.add_node("business", business_analyst)
    workflow.add_node("creative", creative_analyst)
    workflow.add_node("synthesize", synthesizer)

    # Parallel execution pattern
    workflow.set_entry_point("technical")
    workflow.set_entry_point("business")
    workflow.set_entry_point("creative")

    workflow.add_edge("technical", "synthesize")
    workflow.add_edge("business", "synthesize")
    workflow.add_edge("creative", "synthesize")
    workflow.add_edge("synthesize", END)

    app = workflow.compile()

    topic = "The impact of blockchain technology on supply chain management"
    print(f"\nTopic: {topic}\n")

    result = app.invoke({
        "topic": topic,
        "technical_analysis": "",
        "business_analysis": "",
        "creative_analysis": "",
        "combined_report": ""
    })

    print(f"\n📊 Combined Report:")
    print(result["combined_report"][:400] + "...")


def main():
    """Main execution function"""
    print("=" * 60)
    print("Advanced Multi-Agent Workflow Demo")
    print("=" * 60)

    try:
        # Run simple multi-agent example
        simple_multi_agent_example()

        # Run parallel agents example
        parallel_agents_example()

        # Run complex multi-agent task
        task = "Research and analyze the future of renewable energy technologies"
        result = run_multi_agent_task(task)

        print(f"\n{'='*60}")
        print("Final Report:")
        print(f"{'='*60}")
        print(result["final_report"])

        print(f"\n{'='*60}")
        print("✓ All multi-agent demos completed!")
        print(f"Check LangSmith dashboard: {config.LANGCHAIN_PROJECT}")
        print("View the complete trace of agent interactions")
        print(f"{'='*60}")

    except Exception as e:
        print(f"\n❌ Error: {e}")
        print("Make sure your API keys are set correctly")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
