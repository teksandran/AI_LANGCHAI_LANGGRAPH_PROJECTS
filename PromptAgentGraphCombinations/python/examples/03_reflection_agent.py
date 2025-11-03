"""
Example 3: ReflectionPrompt + ReflectionAgent + ReflectionGraph

Purpose: Enables self-improvement and output validation through reflection
Use Case: Auto-correcting chatbots, summarizers, evaluators

Run: python examples/03_reflection_agent.py
"""

import re
from typing import TypedDict, List
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langgraph.graph import StateGraph, END
from dotenv import load_dotenv

load_dotenv()

# ===== PROMPTS =====
GENERATOR_PROMPT = """You are a helpful AI assistant tasked with generating high-quality content.

Task: {task}
Previous attempt (if any): {previous_attempt}
Feedback from reflection (if any): {reflection_feedback}

Generate your response. If this is a revision, improve based on the feedback provided."""

REFLECTOR_PROMPT = """You are a critical evaluator tasked with assessing the quality of AI-generated content.

Original task: {task}
Generated content: {content}

Evaluate on: Accuracy, Completeness, Clarity, Coherence, Conciseness (1-10 each).

Format:
SCORES:
- Accuracy: [1-10]
- Completeness: [1-10]
- Clarity: [1-10]
- Coherence: [1-10]
- Conciseness: [1-10]

OVERALL SCORE: [average]

FEEDBACK: [specific suggestions, write "APPROVED" if score >= 8]"""

FINAL_REVISION_PROMPT = """Create the final polished version.

Original task: {task}
Current content: {content}
All feedback: {all_feedback}

Create the final, polished version incorporating all feedback."""

# ===== STATE =====
class ReflectionState(TypedDict):
    task: str
    content: str
    reflections: List[str]
    scores: List[float]
    iteration: int
    max_iterations: int
    is_approved: bool
    final_content: str

# ===== NODES =====
def generator_node(state: ReflectionState) -> ReflectionState:
    print(f"\n✍️ GENERATOR NODE - Iteration {state['iteration'] + 1}")
    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.7)
    prompt = ChatPromptTemplate.from_template(GENERATOR_PROMPT)

    response = llm.invoke(prompt.format_messages(
        task=state["task"],
        previous_attempt=state["content"] or "None",
        reflection_feedback=state["reflections"][-1] if state["reflections"] else "None"
    ))

    print(f"📝 Generated content ({len(response.content)} chars)")
    return {**state, "content": response.content, "iteration": state["iteration"] + 1}

def reflector_node(state: ReflectionState) -> ReflectionState:
    print("\n🔍 REFLECTOR NODE - Evaluating content")
    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.3)
    prompt = ChatPromptTemplate.from_template(REFLECTOR_PROMPT)

    response = llm.invoke(prompt.format_messages(
        task=state["task"],
        content=state["content"]
    ))

    evaluation = response.content
    score_match = re.search(r"OVERALL SCORE:\s*([\d.]+)", evaluation)
    overall_score = float(score_match.group(1)) if score_match else 0
    is_approved = "APPROVED" in evaluation or overall_score >= 8

    print(f"📊 Overall Score: {overall_score}/10")
    print(f"{'✅ APPROVED' if is_approved else '⚠️ Needs improvement'}")

    feedback_match = re.search(r"FEEDBACK:\s*([\s\S]*)", evaluation)
    feedback = feedback_match.group(1).strip() if feedback_match else evaluation

    return {
        **state,
        "reflections": state["reflections"] + [feedback],
        "scores": state["scores"] + [overall_score],
        "is_approved": is_approved
    }

def final_revision_node(state: ReflectionState) -> ReflectionState:
    print("\n✨ FINAL REVISION NODE")
    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.5)
    prompt = ChatPromptTemplate.from_template(FINAL_REVISION_PROMPT)

    response = llm.invoke(prompt.format_messages(
        task=state["task"],
        content=state["content"],
        all_feedback="\n\n".join(state["reflections"])
    ))

    print("✅ Final revision complete")
    return {**state, "final_content": response.content, "is_approved": True}

# ===== GRAPH =====
def should_continue(state: ReflectionState) -> str:
    if state["is_approved"]:
        return "end"
    if state["iteration"] >= state["max_iterations"]:
        return "final_revision"
    return "reflect"

def should_revise(state: ReflectionState) -> str:
    return "end" if state["is_approved"] else "generate"

def create_reflection_graph() -> StateGraph:
    workflow = StateGraph(ReflectionState)
    workflow.add_node("generator", generator_node)
    workflow.add_node("reflector", reflector_node)
    workflow.add_node("final_revision", final_revision_node)
    workflow.set_entry_point("generator")

    workflow.add_conditional_edges("generator", should_continue, {
        "reflect": "reflector", "final_revision": "final_revision", "end": END
    })
    workflow.add_conditional_edges("reflector", should_revise, {
        "generate": "generator", "end": END
    })
    workflow.add_edge("final_revision", END)

    return workflow.compile()

# ===== MAIN =====
def main():
    print("=" * 80)
    print("🚀 Reflection Agent Example")
    print("=" * 80)

    graph = create_reflection_graph()
    tasks = [
        "Write a concise explanation of how neural networks learn",
        "Create a professional email declining a job offer"
    ]

    for task in tasks:
        print(f"\n📋 Task: {task}")
        result = graph.invoke({
            "task": task, "content": "", "reflections": [], "scores": [],
            "iteration": 0, "max_iterations": 3, "is_approved": False, "final_content": ""
        })

        print(f"\n📊 Iterations: {result['iteration']}, Scores: {result['scores']}")
        print(f"✅ FINAL CONTENT:\n{result['final_content'] or result['content']}\n")

if __name__ == "__main__":
    main()
