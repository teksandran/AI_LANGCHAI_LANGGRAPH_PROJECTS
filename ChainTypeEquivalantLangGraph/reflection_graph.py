"""
Reflection Graph Implementation
Implements self-reflection pattern: Generate -> Reflect -> Revise loop
"""

from typing import TypedDict, Annotated, Literal
from langgraph.graph import StateGraph, END
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage, SystemMessage
from langchain_openai import ChatOpenAI
import operator


# Reflection State
class ReflectionState(TypedDict):
    """State for reflection pattern"""
    messages: Annotated[list[BaseMessage], operator.add]
    task: str
    draft: str
    reflection: str
    revision_count: int
    max_revisions: int
    final_output: str
    quality_score: float


# Node Functions
def generate_draft(state: ReflectionState) -> ReflectionState:
    """Generate initial draft or revised version"""
    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.7)

    task = state.get("task", "")
    reflection = state.get("reflection", "")
    revision_count = state.get("revision_count", 0)

    if revision_count == 0:
        # Initial generation
        system_prompt = """You are a content generator. Create high-quality content based on the given task.
Be creative but ensure accuracy and clarity."""

        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=f"Task: {task}\n\nGenerate content:")
        ]
    else:
        # Revision based on reflection
        previous_draft = state.get("draft", "")
        system_prompt = """You are a content reviser. Improve the draft based on the reflection feedback.
Address all concerns while maintaining the core message."""

        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=f"Original task: {task}\n\nPrevious draft:\n{previous_draft}\n\nReflection:\n{reflection}\n\nCreate improved version:")
        ]

    response = llm.invoke(messages)
    draft = response.content

    return {
        "messages": [AIMessage(content=f"Draft {'created' if revision_count == 0 else 'revised'}:\n{draft[:200]}...")],
        "task": task,
        "draft": draft,
        "reflection": "",
        "revision_count": revision_count,
        "max_revisions": state.get("max_revisions", 3),
        "final_output": "",
        "quality_score": 0.0
    }


def reflect_on_draft(state: ReflectionState) -> ReflectionState:
    """Reflect on the current draft and provide feedback"""
    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)

    draft = state.get("draft", "")
    task = state.get("task", "")

    system_prompt = """You are a critical reviewer. Analyze the draft and provide:

1. Strengths: What works well
2. Weaknesses: What needs improvement
3. Specific suggestions: Concrete ways to improve
4. Quality Score: Rate 0-10 (be honest and critical)

Format:
STRENGTHS:
- [list strengths]

WEAKNESSES:
- [list weaknesses]

SUGGESTIONS:
- [specific improvements]

QUALITY_SCORE: [0-10]
"""

    messages = [
        SystemMessage(content=system_prompt),
        HumanMessage(content=f"Task: {task}\n\nDraft to review:\n{draft}\n\nProvide detailed reflection:")
    ]

    response = llm.invoke(messages)
    reflection = response.content

    # Extract quality score
    quality_score = 0.0
    if "QUALITY_SCORE:" in reflection:
        try:
            score_text = reflection.split("QUALITY_SCORE:")[1].split()[0]
            quality_score = float(score_text)
        except:
            quality_score = 5.0

    return {
        "messages": [AIMessage(content=f"Reflection complete. Quality score: {quality_score}/10")],
        "task": state["task"],
        "draft": draft,
        "reflection": reflection,
        "revision_count": state.get("revision_count", 0) + 1,
        "max_revisions": state["max_revisions"],
        "final_output": "",
        "quality_score": quality_score
    }


def finalize_output(state: ReflectionState) -> ReflectionState:
    """Finalize the output after reflections"""
    draft = state.get("draft", "")
    reflection = state.get("reflection", "")
    quality_score = state.get("quality_score", 0.0)
    revision_count = state.get("revision_count", 0)

    final_output = f"""
=== FINAL OUTPUT ===
Task: {state.get('task', '')}
Revisions: {revision_count}
Final Quality Score: {quality_score}/10

Content:
{draft}

Final Reflection:
{reflection}
"""

    return {
        "messages": [AIMessage(content="Output finalized")],
        "task": state["task"],
        "draft": draft,
        "reflection": reflection,
        "revision_count": revision_count,
        "max_revisions": state["max_revisions"],
        "final_output": final_output,
        "quality_score": quality_score
    }


# Router Functions
def should_continue_reflection(state: ReflectionState) -> Literal["generate", "finalize"]:
    """Decide whether to continue reflecting or finalize"""

    revision_count = state.get("revision_count", 0)
    max_revisions = state.get("max_revisions", 3)
    quality_score = state.get("quality_score", 0.0)

    # If quality is good enough, finalize
    if quality_score >= 8.0:
        return "finalize"

    # If we've hit max revisions, finalize
    if revision_count >= max_revisions:
        return "finalize"

    # Otherwise, continue reflecting
    return "generate"


# Build Reflection Graph
def create_reflection_graph():
    """Create a reflection-based improvement graph"""

    workflow = StateGraph(ReflectionState)

    # Add nodes
    workflow.add_node("generate", generate_draft)
    workflow.add_node("reflect", reflect_on_draft)
    workflow.add_node("finalize", finalize_output)

    # Set entry point
    workflow.set_entry_point("generate")

    # Add edges
    workflow.add_edge("generate", "reflect")

    # Conditional edge: continue or finalize
    workflow.add_conditional_edges(
        "reflect",
        should_continue_reflection,
        {
            "generate": "generate",
            "finalize": "finalize"
        }
    )

    workflow.add_edge("finalize", END)

    return workflow.compile()


# Advanced Reflection with Multiple Reviewers
class MultiReviewState(TypedDict):
    """State for multi-reviewer reflection"""
    messages: Annotated[list[BaseMessage], operator.add]
    task: str
    draft: str
    technical_review: str
    creative_review: str
    clarity_review: str
    overall_score: float
    revision_count: int
    max_revisions: int
    final_output: str


def generate_multi_draft(state: MultiReviewState) -> MultiReviewState:
    """Generate draft for multi-reviewer system"""
    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.7)

    task = state.get("task", "")
    revision_count = state.get("revision_count", 0)

    if revision_count == 0:
        messages = [
            SystemMessage(content="Generate content based on the task."),
            HumanMessage(content=f"Task: {task}")
        ]
    else:
        previous_draft = state.get("draft", "")
        tech_review = state.get("technical_review", "")
        creative_review = state.get("creative_review", "")
        clarity_review = state.get("clarity_review", "")

        feedback = f"""
Technical Review: {tech_review}
Creative Review: {creative_review}
Clarity Review: {clarity_review}
"""
        messages = [
            SystemMessage(content="Revise the draft based on all reviewer feedback."),
            HumanMessage(content=f"Task: {task}\n\nPrevious draft:\n{previous_draft}\n\nFeedback:\n{feedback}\n\nRevise:")
        ]

    response = llm.invoke(messages)

    return {
        "messages": [AIMessage(content="Draft created/revised")],
        "task": task,
        "draft": response.content,
        "technical_review": "",
        "creative_review": "",
        "clarity_review": "",
        "overall_score": 0.0,
        "revision_count": revision_count,
        "max_revisions": state.get("max_revisions", 2),
        "final_output": ""
    }


def technical_reviewer(state: MultiReviewState) -> MultiReviewState:
    """Review technical accuracy"""
    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)

    draft = state.get("draft", "")

    messages = [
        SystemMessage(content="You are a technical reviewer. Check for accuracy, completeness, and technical correctness. Provide score 0-10."),
        HumanMessage(content=f"Review this draft:\n{draft}\n\nProvide technical review with score:")
    ]

    response = llm.invoke(messages)

    return {
        "messages": [AIMessage(content="Technical review complete")],
        "task": state["task"],
        "draft": draft,
        "technical_review": response.content,
        "creative_review": state.get("creative_review", ""),
        "clarity_review": state.get("clarity_review", ""),
        "overall_score": state.get("overall_score", 0.0),
        "revision_count": state["revision_count"],
        "max_revisions": state["max_revisions"],
        "final_output": ""
    }


def creative_reviewer(state: MultiReviewState) -> MultiReviewState:
    """Review creativity and engagement"""
    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)

    draft = state.get("draft", "")

    messages = [
        SystemMessage(content="You are a creative reviewer. Check for engagement, originality, and appeal. Provide score 0-10."),
        HumanMessage(content=f"Review this draft:\n{draft}\n\nProvide creative review with score:")
    ]

    response = llm.invoke(messages)

    return {
        "messages": [AIMessage(content="Creative review complete")],
        "task": state["task"],
        "draft": state["draft"],
        "technical_review": state["technical_review"],
        "creative_review": response.content,
        "clarity_review": state.get("clarity_review", ""),
        "overall_score": state.get("overall_score", 0.0),
        "revision_count": state["revision_count"],
        "max_revisions": state["max_revisions"],
        "final_output": ""
    }


def clarity_reviewer(state: MultiReviewState) -> MultiReviewState:
    """Review clarity and readability"""
    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)

    draft = state.get("draft", "")

    messages = [
        SystemMessage(content="You are a clarity reviewer. Check for readability, structure, and clear communication. Provide score 0-10."),
        HumanMessage(content=f"Review this draft:\n{draft}\n\nProvide clarity review with score:")
    ]

    response = llm.invoke(messages)

    # Calculate overall score
    scores = []
    for review in [state.get("technical_review", ""), state.get("creative_review", ""), response.content]:
        try:
            # Extract score (simple parsing)
            for word in review.split():
                if '/' in word or word.replace('.', '').isdigit():
                    score = float(word.split('/')[0].strip())
                    if 0 <= score <= 10:
                        scores.append(score)
                        break
        except:
            pass

    overall_score = sum(scores) / len(scores) if scores else 5.0

    return {
        "messages": [AIMessage(content=f"All reviews complete. Overall score: {overall_score:.1f}/10")],
        "task": state["task"],
        "draft": state["draft"],
        "technical_review": state["technical_review"],
        "creative_review": state["creative_review"],
        "clarity_review": response.content,
        "overall_score": overall_score,
        "revision_count": state["revision_count"] + 1,
        "max_revisions": state["max_revisions"],
        "final_output": ""
    }


def finalize_multi(state: MultiReviewState) -> MultiReviewState:
    """Finalize multi-review output"""
    final_output = f"""
=== MULTI-REVIEWER REFLECTION OUTPUT ===
Task: {state['task']}
Revisions: {state['revision_count']}
Overall Score: {state['overall_score']:.1f}/10

Final Draft:
{state['draft']}
"""

    return {
        "messages": [AIMessage(content="Multi-review complete")],
        "task": state["task"],
        "draft": state["draft"],
        "technical_review": state["technical_review"],
        "creative_review": state["creative_review"],
        "clarity_review": state["clarity_review"],
        "overall_score": state["overall_score"],
        "revision_count": state["revision_count"],
        "max_revisions": state["max_revisions"],
        "final_output": final_output
    }


def should_continue_multi_review(state: MultiReviewState) -> Literal["generate", "finalize"]:
    """Decide whether to continue multi-review"""
    if state.get("overall_score", 0.0) >= 7.5:
        return "finalize"
    if state.get("revision_count", 0) >= state.get("max_revisions", 2):
        return "finalize"
    return "generate"


def create_multi_reviewer_graph():
    """Create graph with multiple reviewers"""
    workflow = StateGraph(MultiReviewState)

    workflow.add_node("generate", generate_multi_draft)
    workflow.add_node("technical", technical_reviewer)
    workflow.add_node("creative", creative_reviewer)
    workflow.add_node("clarity", clarity_reviewer)
    workflow.add_node("finalize", finalize_multi)

    workflow.set_entry_point("generate")

    # Sequential reviews
    workflow.add_edge("generate", "technical")
    workflow.add_edge("technical", "creative")
    workflow.add_edge("creative", "clarity")

    # Conditional after all reviews
    workflow.add_conditional_edges(
        "clarity",
        should_continue_multi_review,
        {
            "generate": "generate",
            "finalize": "finalize"
        }
    )

    workflow.add_edge("finalize", END)

    return workflow.compile()


if __name__ == "__main__":
    print("Reflection Graph Examples\n")

    # Test basic reflection
    print("1. Basic Reflection Graph:")
    print("=" * 50)
    graph = create_reflection_graph()

    initial_state = {
        "messages": [],
        "task": "Write a short explanation of LangGraph for beginners",
        "draft": "",
        "reflection": "",
        "revision_count": 0,
        "max_revisions": 2,
        "final_output": "",
        "quality_score": 0.0
    }

    result = graph.invoke(initial_state)
    print(f"\nRevisions made: {result['revision_count']}")
    print(f"Final quality score: {result['quality_score']}/10")
    print(result["final_output"][:500] + "...")

    # Test multi-reviewer
    print("\n\n2. Multi-Reviewer Reflection Graph:")
    print("=" * 50)
    multi_graph = create_multi_reviewer_graph()

    multi_state = {
        "messages": [],
        "task": "Write a technical blog post about ReAct agents",
        "draft": "",
        "technical_review": "",
        "creative_review": "",
        "clarity_review": "",
        "overall_score": 0.0,
        "revision_count": 0,
        "max_revisions": 2,
        "final_output": ""
    }

    result = multi_graph.invoke(multi_state)
    print(f"\nRevisions: {result['revision_count']}")
    print(f"Overall Score: {result['overall_score']:.1f}/10")
    print(result["final_output"][:500] + "...")
