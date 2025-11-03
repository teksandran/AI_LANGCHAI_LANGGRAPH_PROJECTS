"""
Multi-Agent Graph Implementation
Implements collaborative multi-agent systems with different specialized agents
"""

from typing import TypedDict, Annotated, Literal
from langgraph.graph import StateGraph, END
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage, SystemMessage
from langchain_openai import ChatOpenAI
import operator


# Multi-Agent State
class MultiAgentState(TypedDict):
    """State shared across multiple agents"""
    messages: Annotated[list[BaseMessage], operator.add]
    task: str
    current_agent: str
    researcher_output: str
    analyst_output: str
    writer_output: str
    reviewer_output: str
    iterations: int
    final_output: str


# Agent Definitions
class ResearcherAgent:
    """Agent specialized in research and information gathering"""

    def __init__(self):
        self.llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.3)
        self.name = "Researcher"

    def execute(self, state: MultiAgentState) -> MultiAgentState:
        """Execute research task"""
        task = state.get("task", "")

        system_prompt = """You are a Research Agent. Your role is to:
1. Gather relevant information about the topic
2. Identify key facts and data points
3. Provide comprehensive background information

Be thorough and factual."""

        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=f"Research task: {task}\n\nProvide research findings:")
        ]

        response = self.llm.invoke(messages)

        return {
            "messages": [AIMessage(content=f"[{self.name}] Research completed")],
            "task": task,
            "current_agent": "researcher",
            "researcher_output": response.content,
            "analyst_output": state.get("analyst_output", ""),
            "writer_output": state.get("writer_output", ""),
            "reviewer_output": state.get("reviewer_output", ""),
            "iterations": state.get("iterations", 0) + 1,
            "final_output": ""
        }


class AnalystAgent:
    """Agent specialized in analysis and insights"""

    def __init__(self):
        self.llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.4)
        self.name = "Analyst"

    def execute(self, state: MultiAgentState) -> MultiAgentState:
        """Execute analysis task"""
        task = state.get("task", "")
        research_output = state.get("researcher_output", "")

        system_prompt = """You are an Analysis Agent. Your role is to:
1. Analyze the research findings
2. Identify patterns and insights
3. Draw meaningful conclusions
4. Provide actionable recommendations

Be analytical and insightful."""

        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=f"Task: {task}\n\nResearch findings:\n{research_output}\n\nProvide analysis:")
        ]

        response = self.llm.invoke(messages)

        return {
            "messages": [AIMessage(content=f"[{self.name}] Analysis completed")],
            "task": task,
            "current_agent": "analyst",
            "researcher_output": research_output,
            "analyst_output": response.content,
            "writer_output": state.get("writer_output", ""),
            "reviewer_output": state.get("reviewer_output", ""),
            "iterations": state.get("iterations", 0) + 1,
            "final_output": ""
        }


class WriterAgent:
    """Agent specialized in content creation"""

    def __init__(self):
        self.llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.7)
        self.name = "Writer"

    def execute(self, state: MultiAgentState) -> MultiAgentState:
        """Execute writing task"""
        task = state.get("task", "")
        research_output = state.get("researcher_output", "")
        analyst_output = state.get("analyst_output", "")

        system_prompt = """You are a Writing Agent. Your role is to:
1. Create engaging, well-structured content
2. Incorporate research findings and analysis
3. Maintain clarity and readability
4. Follow best writing practices

Be creative and engaging."""

        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=f"Task: {task}\n\nResearch:\n{research_output}\n\nAnalysis:\n{analyst_output}\n\nWrite content:")
        ]

        response = self.llm.invoke(messages)

        return {
            "messages": [AIMessage(content=f"[{self.name}] Writing completed")],
            "task": task,
            "current_agent": "writer",
            "researcher_output": research_output,
            "analyst_output": analyst_output,
            "writer_output": response.content,
            "reviewer_output": state.get("reviewer_output", ""),
            "iterations": state.get("iterations", 0) + 1,
            "final_output": ""
        }


class ReviewerAgent:
    """Agent specialized in quality review"""

    def __init__(self):
        self.llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.2)
        self.name = "Reviewer"

    def execute(self, state: MultiAgentState) -> MultiAgentState:
        """Execute review task"""
        writer_output = state.get("writer_output", "")

        system_prompt = """You are a Review Agent. Your role is to:
1. Review content for quality, accuracy, and completeness
2. Check for errors and inconsistencies
3. Provide improvement suggestions
4. Give final approval or request revisions

Be thorough and constructive."""

        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=f"Review this content:\n{writer_output}\n\nProvide review:")
        ]

        response = self.llm.invoke(messages)

        return {
            "messages": [AIMessage(content=f"[{self.name}] Review completed")],
            "task": state["task"],
            "current_agent": "reviewer",
            "researcher_output": state["researcher_output"],
            "analyst_output": state["analyst_output"],
            "writer_output": state["writer_output"],
            "reviewer_output": response.content,
            "iterations": state.get("iterations", 0) + 1,
            "final_output": writer_output
        }


# Node Functions
researcher_agent = ResearcherAgent()
analyst_agent = AnalystAgent()
writer_agent = WriterAgent()
reviewer_agent = ReviewerAgent()


def researcher_node(state: MultiAgentState) -> MultiAgentState:
    """Researcher agent node"""
    return researcher_agent.execute(state)


def analyst_node(state: MultiAgentState) -> MultiAgentState:
    """Analyst agent node"""
    return analyst_agent.execute(state)


def writer_node(state: MultiAgentState) -> MultiAgentState:
    """Writer agent node"""
    return writer_agent.execute(state)


def reviewer_node(state: MultiAgentState) -> MultiAgentState:
    """Reviewer agent node"""
    return reviewer_agent.execute(state)


def coordinator_node(state: MultiAgentState) -> MultiAgentState:
    """Coordinator that manages agent flow"""
    return {
        "messages": [AIMessage(content="[Coordinator] Task initiated")],
        "task": state.get("task", ""),
        "current_agent": "coordinator",
        "researcher_output": "",
        "analyst_output": "",
        "writer_output": "",
        "reviewer_output": "",
        "iterations": 0,
        "final_output": ""
    }


# Build Multi-Agent Graph
def create_multi_agent_graph():
    """Create a collaborative multi-agent graph"""

    workflow = StateGraph(MultiAgentState)

    # Add agent nodes
    workflow.add_node("coordinator", coordinator_node)
    workflow.add_node("researcher", researcher_node)
    workflow.add_node("analyst", analyst_node)
    workflow.add_node("writer", writer_node)
    workflow.add_node("reviewer", reviewer_node)

    # Set entry point
    workflow.set_entry_point("coordinator")

    # Sequential flow through agents
    workflow.add_edge("coordinator", "researcher")
    workflow.add_edge("researcher", "analyst")
    workflow.add_edge("analyst", "writer")
    workflow.add_edge("writer", "reviewer")
    workflow.add_edge("reviewer", END)

    return workflow.compile()


# Advanced: Dynamic Multi-Agent with Routing
class DynamicMultiAgentState(TypedDict):
    """State for dynamic multi-agent system"""
    messages: Annotated[list[BaseMessage], operator.add]
    task: str
    task_type: str
    agent_outputs: dict
    next_agent: str
    iterations: int
    max_iterations: int
    completed: bool


def task_classifier(state: DynamicMultiAgentState) -> DynamicMultiAgentState:
    """Classify task and determine agent routing"""
    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)

    task = state.get("task", "")

    system_prompt = """Classify the task type. Options:
- RESEARCH: Requires information gathering
- ANALYSIS: Requires data analysis
- CREATIVE: Requires creative content
- TECHNICAL: Requires technical expertise
- GENERAL: General purpose task

Respond with just the classification."""

    messages = [
        SystemMessage(content=system_prompt),
        HumanMessage(content=f"Classify: {task}")
    ]

    response = llm.invoke(messages)
    task_type = response.content.strip().upper()

    return {
        "messages": [AIMessage(content=f"Task classified as: {task_type}")],
        "task": task,
        "task_type": task_type,
        "agent_outputs": {},
        "next_agent": "",
        "iterations": 0,
        "max_iterations": state.get("max_iterations", 5),
        "completed": False
    }


def specialized_agent_1(state: DynamicMultiAgentState) -> DynamicMultiAgentState:
    """Specialized agent for research tasks"""
    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.3)

    messages = [
        SystemMessage(content="You are a specialized research agent."),
        HumanMessage(content=f"Task: {state['task']}")
    ]

    response = llm.invoke(messages)
    agent_outputs = state.get("agent_outputs", {})
    agent_outputs["specialist_1"] = response.content

    return {
        "messages": [AIMessage(content="[Specialist 1] Task completed")],
        "task": state["task"],
        "task_type": state["task_type"],
        "agent_outputs": agent_outputs,
        "next_agent": "specialist_2",
        "iterations": state.get("iterations", 0) + 1,
        "max_iterations": state["max_iterations"],
        "completed": False
    }


def specialized_agent_2(state: DynamicMultiAgentState) -> DynamicMultiAgentState:
    """Specialized agent for analysis tasks"""
    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.3)

    previous_output = state.get("agent_outputs", {}).get("specialist_1", "")

    messages = [
        SystemMessage(content="You are a specialized analysis agent."),
        HumanMessage(content=f"Task: {state['task']}\n\nPrevious output: {previous_output}")
    ]

    response = llm.invoke(messages)
    agent_outputs = state.get("agent_outputs", {})
    agent_outputs["specialist_2"] = response.content

    return {
        "messages": [AIMessage(content="[Specialist 2] Task completed")],
        "task": state["task"],
        "task_type": state["task_type"],
        "agent_outputs": agent_outputs,
        "next_agent": "end",
        "iterations": state.get("iterations", 0) + 1,
        "max_iterations": state["max_iterations"],
        "completed": True
    }


def route_to_specialist(state: DynamicMultiAgentState) -> Literal["specialist_1", "specialist_2", "end"]:
    """Route to appropriate specialist agent"""
    task_type = state.get("task_type", "GENERAL")

    if task_type in ["RESEARCH", "GENERAL"]:
        return "specialist_1"
    elif task_type in ["ANALYSIS", "TECHNICAL"]:
        return "specialist_2"
    else:
        return "specialist_1"


def route_after_specialist(state: DynamicMultiAgentState) -> Literal["specialist_2", "end"]:
    """Route after first specialist"""
    next_agent = state.get("next_agent", "end")

    if next_agent == "specialist_2":
        return "specialist_2"

    return "end"


def create_dynamic_multi_agent_graph():
    """Create dynamic multi-agent graph with routing"""

    workflow = StateGraph(DynamicMultiAgentState)

    # Add nodes
    workflow.add_node("classifier", task_classifier)
    workflow.add_node("specialist_1", specialized_agent_1)
    workflow.add_node("specialist_2", specialized_agent_2)

    # Set entry point
    workflow.set_entry_point("classifier")

    # Dynamic routing based on classification
    workflow.add_conditional_edges(
        "classifier",
        route_to_specialist,
        {
            "specialist_1": "specialist_1",
            "specialist_2": "specialist_2",
            "end": END
        }
    )

    # Route after specialist 1
    workflow.add_conditional_edges(
        "specialist_1",
        route_after_specialist,
        {
            "specialist_2": "specialist_2",
            "end": END
        }
    )

    workflow.add_edge("specialist_2", END)

    return workflow.compile()


if __name__ == "__main__":
    print("Multi-Agent Graph Examples\n")

    # Test basic multi-agent collaboration
    print("1. Basic Multi-Agent Collaboration:")
    print("=" * 50)
    graph = create_multi_agent_graph()

    initial_state = {
        "messages": [],
        "task": "Create a comprehensive guide about LangGraph for developers",
        "current_agent": "",
        "researcher_output": "",
        "analyst_output": "",
        "writer_output": "",
        "reviewer_output": "",
        "iterations": 0,
        "final_output": ""
    }

    result = graph.invoke(initial_state)
    print(f"Task: {result['task']}")
    print(f"Iterations: {result['iterations']}")
    print(f"\nFinal Output (first 300 chars):\n{result['final_output'][:300]}...")

    # Test dynamic multi-agent
    print("\n\n2. Dynamic Multi-Agent with Routing:")
    print("=" * 50)
    dynamic_graph = create_dynamic_multi_agent_graph()

    dynamic_state = {
        "messages": [],
        "task": "Analyze the performance characteristics of LangGraph",
        "task_type": "",
        "agent_outputs": {},
        "next_agent": "",
        "iterations": 0,
        "max_iterations": 5,
        "completed": False
    }

    result = dynamic_graph.invoke(dynamic_state)
    print(f"Task Type: {result['task_type']}")
    print(f"Agents involved: {list(result['agent_outputs'].keys())}")
    print(f"Completed: {result['completed']}")
