"""
Example 6: Supervisor Agent with Multi-Agent Coordination

Purpose: Centralized task decomposition and agent coordination
Use Case: Hierarchical multi-agent systems, team coordination

Run: python examples/06_supervisor_multiagent.py
"""

from typing import TypedDict, Dict
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langgraph.graph import StateGraph, END
from dotenv import load_dotenv

load_dotenv()

# ===== PROMPTS =====
SUPERVISOR_PROMPT = """You are a supervisor managing specialized agents.

Available agents:
- researcher: Gathers information and facts
- analyst: Analyzes data and provides insights
- writer: Creates well-written content
- reviewer: Reviews and critiques output

Task: {task}

Previous work: {completed_work}

Decide:
1. FINISH: [summary] - if task is complete
2. DELEGATE: [agent_name] - [specific instruction] - if need work

Decision:"""

AGENT_PROMPTS = {
    "researcher": "You are a research specialist. Gather relevant information.\n\nTask: {instruction}\nContext: {context}",
    "analyst": "You are a data analyst. Analyze and provide insights.\n\nTask: {instruction}\nContext: {context}",
    "writer": "You are a professional writer. Create clear content.\n\nTask: {instruction}\nContext: {context}",
    "reviewer": "You are a quality reviewer. Provide constructive feedback.\n\nTask: {instruction}\nContext: {context}"
}

# ===== STATE =====
class SupervisorState(TypedDict):
    task: str
    current_agent: str
    agent_outputs: Dict[str, str]
    completed_agents: list
    final_output: str
    is_complete: bool
    iterations: int
    max_iterations: int

# ===== NODES =====
def supervisor_node(state: SupervisorState) -> SupervisorState:
    print(f"\n👔 SUPERVISOR - Iteration {state['iterations'] + 1}")
    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.3)

    completed_work = "\n\n".join([
        f"{agent}: {output[:200]}..."
        for agent, output in state["agent_outputs"].items()
        if not agent.endswith("_instruction")
    ]) or "No work completed yet"

    prompt = ChatPromptTemplate.from_template(SUPERVISOR_PROMPT)
    response = llm.invoke(prompt.format_messages(
        task=state["task"],
        completed_work=completed_work
    ))

    decision = response.content.strip()
    print(f"   Decision: {decision[:100]}...")

    if "FINISH:" in decision:
        summary = decision.replace("FINISH:", "").strip()
        print("   ✅ Task marked as complete")
        return {
            **state,
            "is_complete": True,
            "final_output": summary,
            "iterations": state["iterations"] + 1
        }

    if "DELEGATE:" in decision:
        parts = decision.replace("DELEGATE:", "").strip().split("-", 1)
        agent_name = parts[0].strip().lower()
        instruction = parts[1].strip() if len(parts) > 1 else state["task"]

        print(f"   🎯 Delegating to: {agent_name}")

        new_outputs = state["agent_outputs"].copy()
        new_outputs[f"{agent_name}_instruction"] = instruction

        return {
            **state,
            "current_agent": agent_name,
            "agent_outputs": new_outputs,
            "iterations": state["iterations"] + 1
        }

    return {
        **state,
        "is_complete": True,
        "final_output": "Task completed",
        "iterations": state["iterations"] + 1
    }

def create_agent_node(agent_name: str):
    def agent_node(state: SupervisorState) -> SupervisorState:
        print(f"\n{'🔍' if agent_name == 'researcher' else '📊' if agent_name == 'analyst' else '✍️' if agent_name == 'writer' else '🔎'} {agent_name.upper()} AGENT")
        llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.5)

        instruction = state["agent_outputs"].get(f"{agent_name}_instruction", state["task"])
        context = "\n\n".join([
            f"{k}: {v}"
            for k, v in state["agent_outputs"].items()
            if not k.endswith("_instruction")
        ]) or "No previous context"

        prompt = ChatPromptTemplate.from_template(AGENT_PROMPTS[agent_name])
        response = llm.invoke(prompt.format_messages(
            instruction=instruction,
            context=context
        ))

        print("   ✅ Work completed")

        new_outputs = state["agent_outputs"].copy()
        new_outputs[agent_name] = response.content

        return {
            **state,
            "agent_outputs": new_outputs,
            "completed_agents": state["completed_agents"] + [agent_name],
            "current_agent": ""
        }
    return agent_node

# ===== GRAPH =====
def route_to_agent(state: SupervisorState) -> str:
    if state["is_complete"] or state["iterations"] >= state["max_iterations"]:
        return "end"

    agent = state["current_agent"]
    if agent in ["researcher", "analyst", "writer", "reviewer"]:
        return agent

    return "supervisor"

def create_supervisor_graph() -> StateGraph:
    workflow = StateGraph(SupervisorState)

    workflow.add_node("supervisor", supervisor_node)
    workflow.add_node("researcher", create_agent_node("researcher"))
    workflow.add_node("analyst", create_agent_node("analyst"))
    workflow.add_node("writer", create_agent_node("writer"))
    workflow.add_node("reviewer", create_agent_node("reviewer"))

    workflow.set_entry_point("supervisor")

    workflow.add_conditional_edges("supervisor", route_to_agent, {
        "researcher": "researcher",
        "analyst": "analyst",
        "writer": "writer",
        "reviewer": "reviewer",
        "supervisor": "supervisor",
        "end": END
    })

    for agent in ["researcher", "analyst", "writer", "reviewer"]:
        workflow.add_edge(agent, "supervisor")

    return workflow.compile()

# ===== MAIN =====
def main():
    print("=" * 80)
    print("🚀 Supervisor Multi-Agent System Example")
    print("=" * 80)

    graph = create_supervisor_graph()

    tasks = [
        "Research GraphQL and write a brief article about it",
        "Analyze microservices pros/cons and create a summary"
    ]

    for task in tasks:
        print(f"\n📋 Task: {task}")

        result = graph.invoke({
            "task": task,
            "current_agent": "",
            "agent_outputs": {},
            "completed_agents": [],
            "final_output": "",
            "is_complete": False,
            "iterations": 0,
            "max_iterations": 10
        })

        print(f"\n📊 Agents used: {' → '.join(result['completed_agents'])}")
        print(f"✅ FINAL OUTPUT:\n{result['final_output']}\n")

if __name__ == "__main__":
    main()
