"""
ReflectionGraph - Self-evaluate and improve
Demonstrates: Output generation, self-critique, iterative refinement
"""

from typing import TypedDict, Literal
from langgraph.graph import StateGraph, END

# Define state
class ReflectionState(TypedDict):
    task: str
    draft: str
    critique: str
    revision_count: int
    max_revisions: int
    is_satisfactory: bool
    final_output: str
    history: list[dict]

# Node functions
def generate_node(state: ReflectionState) -> ReflectionState:
    """Generate initial draft or revision"""
    revision = state["revision_count"] + 1
    print(f"\n✍️  GENERATE (Revision {revision}):")

    # Simulate generation based on task and critique
    task = state["task"]

    if revision == 1:
        # Initial draft
        if "email" in task.lower():
            draft = "Hi, I wanted to reach out about the project. Let me know. Thanks."
        elif "summary" in task.lower():
            draft = "This is a summary. It covers the main points briefly."
        elif "code" in task.lower():
            draft = "def function():\n    pass  # TODO: implement"
        else:
            draft = f"Initial attempt at: {task}"
    else:
        # Revision based on critique
        previous_draft = state["draft"]
        critique = state["critique"]

        # Simulate improvements
        if "too short" in critique:
            draft = previous_draft + " Added more detail and context to address the concern."
        elif "unclear" in critique:
            draft = previous_draft.replace("briefly", "in detail with examples")
        elif "unprofessional" in critique:
            draft = previous_draft.replace("Hi,", "Dear Sir/Madam,").replace("Let me know", "Please advise")
        elif "incomplete" in critique:
            draft = previous_draft + "\n    # Added implementation\n    return result"
        else:
            draft = previous_draft + " [Refined based on feedback]"

    print(f"   Draft:\n   {draft[:100]}{'...' if len(draft) > 100 else ''}")

    return {
        **state,
        "draft": draft,
        "revision_count": revision,
        "history": state.get("history", []) + [{
            "revision": revision,
            "draft": draft,
            "type": "generation"
        }]
    }

def reflect_node(state: ReflectionState) -> ReflectionState:
    """Critique and evaluate the draft"""
    print(f"\n🤔 REFLECT:")

    draft = state["draft"]
    task = state["task"]

    # Simulate critique
    issues = []

    # Check length
    if len(draft) < 50:
        issues.append("too short")

    # Check for specific task requirements
    if "email" in task.lower():
        if "Hi," in draft or "Let me know" in draft:
            issues.append("too informal/unprofessional")
        if "subject" not in draft.lower():
            issues.append("missing subject line")

    if "summary" in task.lower():
        if "briefly" in draft.lower():
            issues.append("unclear phrasing")

    if "code" in task.lower():
        if "TODO" in draft or "pass" in draft:
            issues.append("incomplete implementation")

    # Determine if satisfactory
    is_satisfactory = len(issues) == 0 or state["revision_count"] >= state["max_revisions"]

    if is_satisfactory:
        critique = "✅ Output meets requirements."
        print(f"   {critique}")
    else:
        critique = f"Issues found: {', '.join(issues)}"
        print(f"   ⚠️  {critique}")

    return {
        **state,
        "critique": critique,
        "is_satisfactory": is_satisfactory,
        "history": state["history"] + [{
            "revision": state["revision_count"],
            "critique": critique,
            "is_satisfactory": is_satisfactory,
            "type": "reflection"
        }]
    }

def finalize_node(state: ReflectionState) -> ReflectionState:
    """Finalize the output"""
    print(f"\n✅ FINALIZE:")

    final_output = state["draft"]
    print(f"   Final output approved after {state['revision_count']} revision(s)")

    return {
        **state,
        "final_output": final_output
    }

# Routing functions
def should_continue_refining(state: ReflectionState) -> Literal["refine", "finalize"]:
    """Decide whether to refine or finalize"""
    if state["is_satisfactory"]:
        return "finalize"
    return "refine"

# Build the graph
def create_reflection_graph() -> StateGraph:
    """Create reflection graph"""
    workflow = StateGraph(ReflectionState)

    # Add nodes
    workflow.add_node("generate", generate_node)
    workflow.add_node("reflect", reflect_node)
    workflow.add_node("finalize", finalize_node)

    # Set entry point
    workflow.set_entry_point("generate")

    # Add edges
    workflow.add_edge("generate", "reflect")

    # Conditional routing
    workflow.add_conditional_edges(
        "reflect",
        should_continue_refining,
        {
            "refine": "generate",
            "finalize": "finalize"
        }
    )

    workflow.add_edge("finalize", END)

    return workflow.compile()

# Example usage
if __name__ == "__main__":
    print("=" * 70)
    print("ReflectionGraph Example - Self-Improvement Through Reflection")
    print("=" * 70)

    app = create_reflection_graph()

    # Test cases
    test_cases = [
        {
            "task": "Write a professional email to a client about project status",
            "max_revisions": 3
        },
        {
            "task": "Create a summary of the quarterly report",
            "max_revisions": 2
        },
        {
            "task": "Write code for a data validation function",
            "max_revisions": 3
        }
    ]

    for i, test_case in enumerate(test_cases, 1):
        print(f"\n{'=' * 70}")
        print(f"Task {i}: {test_case['task']}")
        print(f"{'=' * 70}")

        initial_state: ReflectionState = {
            "task": test_case["task"],
            "draft": "",
            "critique": "",
            "revision_count": 0,
            "max_revisions": test_case["max_revisions"],
            "is_satisfactory": False,
            "final_output": "",
            "history": []
        }

        final_state = app.invoke(initial_state)

        print(f"\n📊 Summary:")
        print(f"   Revisions made: {final_state['revision_count']}")
        print(f"   Final critique: {final_state['critique']}")
        print(f"\n   Final output:")
        print(f"   {final_state['final_output'][:150]}{'...' if len(final_state['final_output']) > 150 else ''}")
