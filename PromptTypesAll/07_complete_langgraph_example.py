"""
Complete Working LangGraph Example
A full implementation of a multi-agent workflow with all prompt types
"""

from typing import TypedDict, Annotated, Literal
from langchain.prompts import ChatPromptTemplate, PromptTemplate
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
from langgraph.graph import StateGraph, END, START
from langgraph.checkpoint.memory import MemorySaver
import operator
import os
from dotenv import load_dotenv

load_dotenv()

# ============================================================================
# Define State
# ============================================================================

class AgentState(TypedDict):
    """State shared across all agents in the workflow"""
    task: str
    research: str
    analysis: str
    code: str
    review: str
    messages: Annotated[list, operator.add]
    next_step: str
    iterations: int


# ============================================================================
# Define Prompts for Each Agent
# ============================================================================

# Router Prompt
router_prompt = ChatPromptTemplate.from_messages([
    ("system", """You are a task router. Analyze the task and determine the workflow:

Workflows:
- simple: Direct code generation (simple requests)
- research_first: Research then code (needs external info)
- full_workflow: Research -> Analyze -> Code -> Review (complex tasks)

Respond with ONLY: simple, research_first, or full_workflow"""),
    ("human", "Task: {task}")
])

# Researcher Prompt
researcher_prompt = ChatPromptTemplate.from_messages([
    ("system", """You are a research agent. For the given task:
1. Identify what information is needed
2. Outline relevant concepts, libraries, or approaches
3. Provide context that would help in implementation

Be concise but thorough."""),
    ("human", "Task: {task}")
])

# Analyzer Prompt
analyzer_prompt = ChatPromptTemplate.from_messages([
    ("system", """You are an analysis agent. Given research, you should:
1. Break down the problem
2. Identify the best approach
3. Outline the solution architecture
4. Note any considerations or edge cases"""),
    ("human", """Task: {task}

Research findings:
{research}

Provide your analysis:""")
])

# Coder Prompt
coder_prompt = ChatPromptTemplate.from_messages([
    ("system", """You are a coding agent. Write clean, production-ready code.

Guidelines:
- Include docstrings and type hints
- Handle errors appropriately
- Follow best practices
- Add helpful comments
- Make it modular and testable"""),
    ("human", """Task: {task}

{context}

Write the code:""")
])

# Reviewer Prompt (Critic)
reviewer_prompt = ChatPromptTemplate.from_messages([
    ("system", """You are a code reviewer. Evaluate the code on:
1. Correctness
2. Efficiency
3. Best practices
4. Error handling
5. Readability

Provide constructive feedback and suggest improvements if needed."""),
    ("human", """Task: {task}

Code:
{code}

Review:""")
])


# ============================================================================
# Define Agent Functions
# ============================================================================

def router_agent(state: AgentState) -> AgentState:
    """Route to appropriate workflow"""
    print("\n[ROUTER] Analyzing task...")

    llm = ChatOpenAI(temperature=0, model="gpt-3.5-turbo")

    try:
        result = router_prompt | llm
        response = result.invoke({"task": state["task"]})

        workflow = response.content.strip().lower()
        print(f"[ROUTER] Selected workflow: {workflow}")

        state["next_step"] = workflow
        state["messages"].append(SystemMessage(content=f"Routing: {workflow}"))

    except Exception as e:
        print(f"[ROUTER] Error: {e}. Defaulting to simple workflow.")
        state["next_step"] = "simple"

    return state


def researcher_agent(state: AgentState) -> AgentState:
    """Research relevant information"""
    print("\n[RESEARCHER] Gathering information...")

    llm = ChatOpenAI(temperature=0.7, model="gpt-3.5-turbo")

    try:
        result = researcher_prompt | llm
        response = result.invoke({"task": state["task"]})

        state["research"] = response.content
        state["messages"].append(AIMessage(content=f"Research: {response.content[:100]}..."))
        print("[RESEARCHER] Research completed")

    except Exception as e:
        print(f"[RESEARCHER] Error: {e}")
        state["research"] = "No research available"

    return state


def analyzer_agent(state: AgentState) -> AgentState:
    """Analyze and plan solution"""
    print("\n[ANALYZER] Analyzing requirements...")

    llm = ChatOpenAI(temperature=0.3, model="gpt-3.5-turbo")

    try:
        result = analyzer_prompt | llm
        response = result.invoke({
            "task": state["task"],
            "research": state.get("research", "No research available")
        })

        state["analysis"] = response.content
        state["messages"].append(AIMessage(content=f"Analysis: {response.content[:100]}..."))
        print("[ANALYZER] Analysis completed")

    except Exception as e:
        print(f"[ANALYZER] Error: {e}")
        state["analysis"] = "No analysis available"

    return state


def coder_agent(state: AgentState) -> AgentState:
    """Generate code"""
    print("\n[CODER] Writing code...")

    llm = ChatOpenAI(temperature=0.2, model="gpt-3.5-turbo")

    # Build context from previous steps
    context_parts = []
    if state.get("research"):
        context_parts.append(f"Research:\n{state['research']}")
    if state.get("analysis"):
        context_parts.append(f"\nAnalysis:\n{state['analysis']}")

    context = "\n".join(context_parts) if context_parts else "No additional context"

    try:
        result = coder_prompt | llm
        response = result.invoke({
            "task": state["task"],
            "context": context
        })

        state["code"] = response.content
        state["messages"].append(AIMessage(content=f"Code generated: {len(response.content)} chars"))
        print("[CODER] Code generation completed")

    except Exception as e:
        print(f"[CODER] Error: {e}")
        state["code"] = f"# Error generating code: {e}"

    return state


def reviewer_agent(state: AgentState) -> AgentState:
    """Review code"""
    print("\n[REVIEWER] Reviewing code...")

    llm = ChatOpenAI(temperature=0.3, model="gpt-3.5-turbo")

    try:
        result = reviewer_prompt | llm
        response = result.invoke({
            "task": state["task"],
            "code": state.get("code", "No code available")
        })

        state["review"] = response.content
        state["messages"].append(AIMessage(content=f"Review: {response.content[:100]}..."))
        print("[REVIEWER] Review completed")

    except Exception as e:
        print(f"[REVIEWER] Error: {e}")
        state["review"] = "No review available"

    return state


# ============================================================================
# Routing Logic
# ============================================================================

def route_after_router(state: AgentState) -> str:
    """Determine next node after routing"""
    workflow = state.get("next_step", "simple")

    if workflow == "simple":
        return "coder"
    elif workflow == "research_first":
        return "researcher"
    else:  # full_workflow
        return "researcher"


def route_after_research(state: AgentState) -> str:
    """Determine next node after research"""
    workflow = state.get("next_step", "simple")

    if workflow == "research_first":
        return "coder"
    else:  # full_workflow
        return "analyzer"


def should_continue(state: AgentState) -> str:
    """Determine if we should continue or end"""
    return "end"


# ============================================================================
# Build the Graph
# ============================================================================

def create_workflow():
    """Create the LangGraph workflow"""

    # Initialize graph
    workflow = StateGraph(AgentState)

    # Add nodes
    workflow.add_node("router", router_agent)
    workflow.add_node("researcher", researcher_agent)
    workflow.add_node("analyzer", analyzer_agent)
    workflow.add_node("coder", coder_agent)
    workflow.add_node("reviewer", reviewer_agent)

    # Add edges
    workflow.add_edge(START, "router")

    # Conditional routing from router
    workflow.add_conditional_edges(
        "router",
        route_after_router,
        {
            "coder": "coder",
            "researcher": "researcher"
        }
    )

    # Conditional routing from researcher
    workflow.add_conditional_edges(
        "researcher",
        route_after_research,
        {
            "coder": "coder",
            "analyzer": "analyzer"
        }
    )

    # From analyzer to coder
    workflow.add_edge("analyzer", "coder")

    # From coder to reviewer
    workflow.add_edge("coder", "reviewer")

    # From reviewer to end
    workflow.add_edge("reviewer", END)

    return workflow


# ============================================================================
# Main Execution
# ============================================================================

def run_workflow(task: str):
    """Run the complete workflow"""

    print("=" * 80)
    print("COMPLETE LANGGRAPH WORKFLOW")
    print("=" * 80)
    print(f"\nTask: {task}\n")

    # Create workflow
    workflow = create_workflow()

    # Compile with checkpointing
    memory = MemorySaver()
    app = workflow.compile(checkpointer=memory)

    # Initial state
    initial_state = {
        "task": task,
        "research": "",
        "analysis": "",
        "code": "",
        "review": "",
        "messages": [],
        "next_step": "",
        "iterations": 0
    }

    # Run workflow
    config = {"configurable": {"thread_id": "1"}}

    try:
        final_state = app.invoke(initial_state, config)

        # Display results
        print("\n" + "=" * 80)
        print("RESULTS")
        print("=" * 80)

        if final_state.get("research"):
            print("\n[RESEARCH]")
            print(final_state["research"])

        if final_state.get("analysis"):
            print("\n[ANALYSIS]")
            print(final_state["analysis"])

        if final_state.get("code"):
            print("\n[CODE]")
            print(final_state["code"])

        if final_state.get("review"):
            print("\n[REVIEW]")
            print(final_state["review"])

        print("\n" + "=" * 80)

    except Exception as e:
        print(f"\nError running workflow: {e}")
        print("\nNote: This example requires an OpenAI API key.")
        print("Set OPENAI_API_KEY in your .env file to run the complete workflow.")


if __name__ == "__main__":
    # Example tasks to test different workflows

    # Simple task - should go directly to coder
    # run_workflow("Write a Python function to calculate factorial")

    # Medium task - should do research first
    # run_workflow("Create a REST API endpoint for user authentication")

    # Complex task - should do full workflow
    run_workflow("Build a caching system that handles concurrent requests with LRU eviction")

    print("\n" + "=" * 80)
    print("To run this example:")
    print("1. Set OPENAI_API_KEY in .env file")
    print("2. Uncomment one of the task examples above")
    print("3. Run: python 07_complete_langgraph_example.py")
    print("=" * 80)
