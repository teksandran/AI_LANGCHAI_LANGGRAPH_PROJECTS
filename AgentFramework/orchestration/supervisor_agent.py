"""
Supervisor Multi-Agent System Implementation
A supervisor agent coordinates multiple specialized worker agents.
"""

from typing import TypedDict, Annotated, Sequence, List, Literal
from langchain_openai import ChatOpenAI
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage, SystemMessage
from langgraph.graph import StateGraph, END
import operator
import json
from dotenv import load_dotenv

load_dotenv()


class SupervisorState(TypedDict):
    messages: Annotated[Sequence[BaseMessage], operator.add]
    task: str
    next_worker: str
    work_results: dict
    iteration: int


def create_supervisor_agent():
    """Create a Supervisor agent that coordinates worker agents."""

    supervisor_llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.3)
    worker_llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.7)

    # Define worker capabilities
    workers = {
        "researcher": "Gathers information and conducts research on topics",
        "analyst": "Analyzes data and provides insights and conclusions",
        "writer": "Creates well-written content and documents",
        "reviewer": "Reviews and critiques work for quality assurance"
    }

    def supervisor_node(state: SupervisorState):
        """Supervisor decides which worker to use next or if work is complete."""
        messages = state["messages"]
        task = state.get("task", "")
        work_results = state.get("work_results", {})

        if not task:
            for msg in messages:
                if isinstance(msg, HumanMessage):
                    task = msg.content
                    break

        # Build context from completed work
        context = ""
        if work_results:
            context = "\n\nCompleted work:\n"
            for worker, result in work_results.items():
                context += f"- {worker}: {result[:200]}...\n"

        system_prompt = SystemMessage(content=f"""You are a supervisor coordinating a team of specialized workers.

Available workers:
{json.dumps(workers, indent=2)}

Your task: {task}
{context}

Decide which worker should act next, or if the task is complete.

Respond with JSON:
{{
    "next_worker": "worker_name" or "FINISH",
    "reasoning": "Why this worker or why finished",
    "instruction": "Specific instruction for the worker"
}}
""")

        response = supervisor_llm.invoke([system_prompt] + list(messages[-3:]))

        # Parse decision
        try:
            content = response.content
            if "```json" in content:
                content = content.split("```json")[1].split("```")[0]
            elif "```" in content:
                content = content.split("```")[1].split("```")[0]

            decision = json.loads(content.strip())
        except:
            # Fallback
            decision = {
                "next_worker": "FINISH",
                "reasoning": "Unable to parse decision",
                "instruction": ""
            }

        next_worker = decision.get("next_worker", "FINISH")

        supervisor_msg = AIMessage(
            content=f"👔 Supervisor: Assigning to {next_worker}\nReasoning: {decision.get('reasoning', '')}"
        )

        return {
            "messages": [supervisor_msg],
            "task": task,
            "next_worker": next_worker,
            "iteration": state.get("iteration", 0) + 1
        }

    def researcher_node(state: SupervisorState):
        """Researcher worker gathers information."""
        messages = state["messages"]
        task = state.get("task", "")

        # Extract instruction from supervisor
        instruction = task
        for msg in reversed(messages):
            if isinstance(msg, AIMessage) and "Supervisor" in msg.content:
                # Try to extract instruction
                break

        system_prompt = SystemMessage(content="""You are a research specialist.
Gather relevant information, facts, and context about the topic.
Be thorough and cite key points.""")

        response = worker_llm.invoke([system_prompt, HumanMessage(content=f"Research: {instruction}")])

        work_results = state.get("work_results", {})
        work_results["researcher"] = response.content

        research_msg = AIMessage(content=f"🔍 Researcher:\n{response.content}")

        return {
            "messages": [research_msg],
            "work_results": work_results
        }

    def analyst_node(state: SupervisorState):
        """Analyst worker analyzes information."""
        messages = state["messages"]
        work_results = state.get("work_results", {})

        # Get research data
        research_data = work_results.get("researcher", "No research available")

        system_prompt = SystemMessage(content="""You are an analysis specialist.
Analyze the information, identify patterns, draw insights and conclusions.
Be analytical and objective.""")

        prompt = f"Analyze this information:\n\n{research_data}"
        response = worker_llm.invoke([system_prompt, HumanMessage(content=prompt)])

        work_results["analyst"] = response.content

        analyst_msg = AIMessage(content=f"📊 Analyst:\n{response.content}")

        return {
            "messages": [analyst_msg],
            "work_results": work_results
        }

    def writer_node(state: SupervisorState):
        """Writer worker creates content."""
        messages = state["messages"]
        work_results = state.get("work_results", {})
        task = state.get("task", "")

        # Get previous work
        research = work_results.get("researcher", "")
        analysis = work_results.get("analyst", "")

        context = f"Research: {research}\n\nAnalysis: {analysis}"

        system_prompt = SystemMessage(content="""You are a writing specialist.
Create clear, well-structured content based on the research and analysis.
Make it engaging and professional.""")

        prompt = f"Write content for: {task}\n\nBased on:\n{context}"
        response = worker_llm.invoke([system_prompt, HumanMessage(content=prompt)])

        work_results["writer"] = response.content

        writer_msg = AIMessage(content=f"✍️ Writer:\n{response.content}")

        return {
            "messages": [writer_msg],
            "work_results": work_results
        }

    def reviewer_node(state: SupervisorState):
        """Reviewer worker reviews the work."""
        messages = state["messages"]
        work_results = state.get("work_results", {})

        # Get content to review
        content = work_results.get("writer", "No content available")

        system_prompt = SystemMessage(content="""You are a quality assurance specialist.
Review the content for quality, accuracy, clarity, and completeness.
Provide constructive feedback.""")

        prompt = f"Review this content:\n\n{content}"
        response = worker_llm.invoke([system_prompt, HumanMessage(content=prompt)])

        work_results["reviewer"] = response.content

        reviewer_msg = AIMessage(content=f"✅ Reviewer:\n{response.content}")

        return {
            "messages": [reviewer_msg],
            "work_results": work_results
        }

    def route_to_worker(state: SupervisorState) -> Literal["researcher", "analyst", "writer", "reviewer", "supervisor", "__end__"]:
        """Route to the appropriate worker or end."""
        next_worker = state.get("next_worker", "FINISH")
        iteration = state.get("iteration", 0)

        if next_worker == "FINISH" or iteration >= 10:
            return "__end__"

        if next_worker in workers:
            return next_worker

        return "supervisor"

    # Create the graph
    workflow = StateGraph(SupervisorState)

    # Add nodes
    workflow.add_node("supervisor", supervisor_node)
    workflow.add_node("researcher", researcher_node)
    workflow.add_node("analyst", analyst_node)
    workflow.add_node("writer", writer_node)
    workflow.add_node("reviewer", reviewer_node)

    # Add edges
    workflow.set_entry_point("supervisor")

    # All workers return to supervisor
    for worker in workers.keys():
        workflow.add_edge(worker, "supervisor")

    # Supervisor routes to workers or ends
    workflow.add_conditional_edges(
        "supervisor",
        route_to_worker,
        {
            "researcher": "researcher",
            "analyst": "analyst",
            "writer": "writer",
            "reviewer": "reviewer",
            "__end__": END
        }
    )

    return workflow.compile()


# Example usage
if __name__ == "__main__":
    agent = create_supervisor_agent()

    initial_state = {
        "messages": [
            HumanMessage(content="Create a brief report on the benefits of renewable energy")
        ],
        "task": "",
        "next_worker": "",
        "work_results": {},
        "iteration": 0
    }

    print("Supervisor Multi-Agent System Example")
    print("=" * 50)

    result = agent.invoke(initial_state)

    print("\n📋 Task:")
    print(result["task"])

    print("\n📝 Agent Interactions:")
    for msg in result["messages"]:
        if isinstance(msg, AIMessage):
            print(f"\n{msg.content}")

    print("\n" + "=" * 50)
    print(f"✅ Completed with {len(result['work_results'])} workers contributing")
