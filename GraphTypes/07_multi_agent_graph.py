"""
MultiAgentGraph - Multi-agent collaboration
Demonstrates: Agent coordination, task delegation, collaborative problem solving
"""

from typing import TypedDict, Literal
from langgraph.graph import StateGraph, END

# Define state
class MultiAgentState(TypedDict):
    task: str
    task_type: str
    researcher_output: str
    analyst_output: str
    writer_output: str
    reviewer_output: str
    final_output: str
    current_agent: str
    completed_agents: list[str]

# Agent node functions
def coordinator_node(state: MultiAgentState) -> MultiAgentState:
    """Coordinate and delegate tasks"""
    print(f"\n👔 COORDINATOR: Analyzing task...")

    task = state["task"].lower()

    # Determine task type and required agents
    if "report" in task or "analysis" in task:
        task_type = "analytical"
        print(f"   Task type: {task_type}")
        print(f"   Required agents: Researcher → Analyst → Writer → Reviewer")
    elif "article" in task or "blog" in task:
        task_type = "content"
        print(f"   Task type: {task_type}")
        print(f"   Required agents: Researcher → Writer → Reviewer")
    else:
        task_type = "general"
        print(f"   Task type: {task_type}")
        print(f"   Required agents: Researcher → Writer")

    return {
        **state,
        "task_type": task_type,
        "current_agent": "researcher",
        "completed_agents": []
    }

def researcher_agent(state: MultiAgentState) -> MultiAgentState:
    """Research and gather information"""
    print(f"\n🔍 RESEARCHER AGENT: Gathering information...")

    # Simulate research
    task = state["task"]
    research = f"""
Research findings for: {task}
- Key data point 1: Market size is growing at 15% annually
- Key data point 2: User satisfaction scores average 4.2/5
- Key data point 3: Main competitors have 60% market share
- Key data point 4: Emerging trends include AI integration
"""

    print(f"   Gathered {len(research.split('-')) - 1} key data points")

    return {
        **state,
        "researcher_output": research,
        "current_agent": "analyst" if state["task_type"] == "analytical" else "writer",
        "completed_agents": state.get("completed_agents", []) + ["researcher"]
    }

def analyst_agent(state: MultiAgentState) -> MultiAgentState:
    """Analyze the research data"""
    print(f"\n📊 ANALYST AGENT: Analyzing data...")

    # Simulate analysis
    research = state["researcher_output"]
    analysis = f"""
Analysis based on research:
- Growth trend: Strong positive trajectory (15% CAGR)
- Customer satisfaction: Above industry average (4.2 vs 3.8)
- Market position: Opportunity to capture 20% of remaining 40% market
- Strategic recommendation: Invest in AI capabilities to stay competitive
- Risk factors: Market saturation in 3-5 years
"""

    print(f"   Completed analysis with {len(analysis.split('-')) - 1} insights")

    return {
        **state,
        "analyst_output": analysis,
        "current_agent": "writer",
        "completed_agents": state["completed_agents"] + ["analyst"]
    }

def writer_agent(state: MultiAgentState) -> MultiAgentState:
    """Write the content"""
    print(f"\n✍️  WRITER AGENT: Drafting content...")

    # Simulate writing
    task = state["task"]

    if state["task_type"] == "analytical":
        content = f"""
Executive Summary: {task}

Based on comprehensive research and analysis, we present the following findings:

1. Market Overview
{state['researcher_output'][:100]}...

2. Key Insights
{state['analyst_output'][:100]}...

3. Recommendations
Our analysis suggests a strategic focus on AI integration while maintaining
current customer satisfaction levels.

4. Conclusion
The market presents significant opportunities for growth over the next 3-5 years.
"""
    else:
        content = f"""
{task}

Introduction:
Based on our research, we've compiled this comprehensive overview.

Key Findings:
{state['researcher_output'][:150]}...

Conclusion:
These insights provide a solid foundation for decision-making.
"""

    print(f"   Drafted content ({len(content)} characters)")

    return {
        **state,
        "writer_output": content,
        "current_agent": "reviewer",
        "completed_agents": state["completed_agents"] + ["writer"]
    }

def reviewer_agent(state: MultiAgentState) -> MultiAgentState:
    """Review and provide feedback"""
    print(f"\n✅ REVIEWER AGENT: Reviewing content...")

    # Simulate review
    content = state["writer_output"]

    review_notes = """
Review Notes:
✓ Structure is clear and logical
✓ Key points are well-articulated
✓ Data is properly referenced
✓ Recommendations are actionable
Suggested minor edits: Polish conclusion section
Overall: Approved for publication
"""

    print(f"   Review completed: APPROVED")

    # Final output combines everything
    final = f"{content}\n\n---\n{review_notes}"

    return {
        **state,
        "reviewer_output": review_notes,
        "final_output": final,
        "current_agent": "complete",
        "completed_agents": state["completed_agents"] + ["reviewer"]
    }

def finalize_node(state: MultiAgentState) -> MultiAgentState:
    """Finalize the collaborative output"""
    print(f"\n🏁 FINALIZATION: Compiling results...")

    if not state.get("final_output"):
        # If no reviewer, writer output is final
        final_output = state["writer_output"]
    else:
        final_output = state["final_output"]

    print(f"   Agents involved: {', '.join(state['completed_agents'])}")
    print(f"   Final output length: {len(final_output)} characters")

    return {
        **state,
        "final_output": final_output
    }

# Routing functions
def route_to_next_agent(state: MultiAgentState) -> Literal["researcher", "analyst", "writer", "reviewer", "finalize"]:
    """Route to the next agent based on current state"""
    current = state.get("current_agent", "researcher")

    if current == "complete":
        return "finalize"

    return current

# Build the graph
def create_multi_agent_graph() -> StateGraph:
    """Create multi-agent collaboration graph"""
    workflow = StateGraph(MultiAgentState)

    # Add nodes
    workflow.add_node("coordinator", coordinator_node)
    workflow.add_node("researcher", researcher_agent)
    workflow.add_node("analyst", analyst_agent)
    workflow.add_node("writer", writer_agent)
    workflow.add_node("reviewer", reviewer_agent)
    workflow.add_node("finalize", finalize_node)

    # Set entry point
    workflow.set_entry_point("coordinator")

    # Coordinator routes to first agent
    workflow.add_edge("coordinator", "researcher")

    # Dynamic routing between agents
    workflow.add_conditional_edges(
        "researcher",
        route_to_next_agent,
        {
            "analyst": "analyst",
            "writer": "writer",
            "finalize": "finalize"
        }
    )

    workflow.add_conditional_edges(
        "analyst",
        route_to_next_agent,
        {
            "writer": "writer",
            "finalize": "finalize"
        }
    )

    workflow.add_conditional_edges(
        "writer",
        route_to_next_agent,
        {
            "reviewer": "reviewer",
            "finalize": "finalize"
        }
    )

    workflow.add_conditional_edges(
        "reviewer",
        route_to_next_agent,
        {
            "finalize": "finalize"
        }
    )

    workflow.add_edge("finalize", END)

    return workflow.compile()

# Example usage
if __name__ == "__main__":
    print("=" * 70)
    print("MultiAgentGraph Example - Multi-Agent Collaboration")
    print("=" * 70)

    app = create_multi_agent_graph()

    # Test cases
    test_cases = [
        "Create a market analysis report for Q4",
        "Write a blog article about emerging tech trends",
    ]

    for i, task in enumerate(test_cases, 1):
        print(f"\n{'=' * 70}")
        print(f"Task {i}: {task}")
        print(f"{'=' * 70}")

        initial_state: MultiAgentState = {
            "task": task,
            "task_type": "",
            "researcher_output": "",
            "analyst_output": "",
            "writer_output": "",
            "reviewer_output": "",
            "final_output": "",
            "current_agent": "",
            "completed_agents": []
        }

        final_state = app.invoke(initial_state)

        print(f"\n📊 Collaboration Summary:")
        print(f"   Task type: {final_state['task_type']}")
        print(f"   Agents involved: {len(final_state['completed_agents'])}")
        print(f"   Agent chain: {' → '.join(final_state['completed_agents'])}")
        print(f"\n   Output preview:")
        print(f"   {final_state['final_output'][:200]}...")
