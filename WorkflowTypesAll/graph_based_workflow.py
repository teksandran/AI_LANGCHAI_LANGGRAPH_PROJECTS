"""
Graph-Based Workflow using LangGraph
This demonstrates a complex graph structure with cycles, multiple paths, and interconnected nodes.
Simulates a content moderation and processing pipeline.
"""

from typing import TypedDict, Literal
from langgraph.graph import StateGraph, END


class GraphState(TypedDict):
    """State for graph-based workflow."""
    content: str
    content_type: str
    is_safe: bool
    quality_score: int
    needs_review: bool
    review_count: int
    max_reviews: int
    enriched_content: str
    tags: list[str]
    final_status: str
    processing_log: list[str]


def content_analyzer(state: GraphState) -> GraphState:
    """Analyze content type and initial properties."""
    print("📍 Content Analyzer: Analyzing content...")

    content = state["content"].lower()

    # Determine content type
    if "image" in content or "photo" in content:
        state["content_type"] = "image"
    elif "video" in content:
        state["content_type"] = "video"
    elif "text" in content or "article" in content:
        state["content_type"] = "text"
    else:
        state["content_type"] = "unknown"

    state["processing_log"].append(f"Analyzed as {state['content_type']} content")
    print(f"   Type: {state['content_type']}")

    return state


def safety_checker(state: GraphState) -> GraphState:
    """Check content safety."""
    print("📍 Safety Checker: Validating content safety...")

    # Simple safety check
    unsafe_keywords = ["spam", "malicious", "unsafe", "harmful"]
    content_lower = state["content"].lower()

    state["is_safe"] = not any(keyword in content_lower for keyword in unsafe_keywords)

    status = "✓ Safe" if state["is_safe"] else "⚠️  Unsafe"
    state["processing_log"].append(f"Safety check: {status}")
    print(f"   {status}")

    return state


def safety_router(state: GraphState) -> Literal["quality_evaluator", "reject_content"]:
    """Route based on safety check."""
    if state["is_safe"]:
        print("🔀 Routing to quality evaluation")
        return "quality_evaluator"
    else:
        print("🔀 Routing to rejection")
        return "reject_content"


def quality_evaluator(state: GraphState) -> GraphState:
    """Evaluate content quality."""
    print("📍 Quality Evaluator: Scoring content quality...")

    # Simple quality scoring based on content length and type
    content_length = len(state["content"])

    if content_length < 20:
        state["quality_score"] = 3
    elif content_length < 50:
        state["quality_score"] = 6
    else:
        state["quality_score"] = 9

    state["processing_log"].append(f"Quality score: {state['quality_score']}/10")
    print(f"   Score: {state['quality_score']}/10")

    # Determine if needs review
    state["needs_review"] = state["quality_score"] < 5

    return state


def quality_router(state: GraphState) -> Literal["human_review", "content_enricher"]:
    """Route based on quality score."""
    if state["needs_review"] and state["review_count"] < state["max_reviews"]:
        print("🔀 Routing to human review")
        return "human_review"
    else:
        print("🔀 Routing to content enricher")
        return "content_enricher"


def human_review(state: GraphState) -> GraphState:
    """Simulate human review process."""
    print("📍 Human Review: Content under review...")

    state["review_count"] += 1
    state["processing_log"].append(f"Human review #{state['review_count']}")

    # Simulate review improving quality
    state["quality_score"] += 2

    print(f"   Review #{state['review_count']} completed")
    print(f"   Updated quality score: {state['quality_score']}/10")

    # Check if still needs review
    state["needs_review"] = state["quality_score"] < 7 and state["review_count"] < state["max_reviews"]

    return state


def review_router(state: GraphState) -> Literal["content_enricher", "human_review"]:
    """Route after review - may loop back or proceed."""
    if state["needs_review"]:
        print("🔀 Needs another review cycle")
        return "human_review"
    else:
        print("🔀 Review complete, proceeding to enrichment")
        return "content_enricher"


def content_enricher(state: GraphState) -> GraphState:
    """Enrich content with metadata and tags."""
    print("📍 Content Enricher: Adding metadata...")

    # Add tags based on content type
    state["tags"] = [state["content_type"], "processed", "approved"]

    if state["quality_score"] >= 8:
        state["tags"].append("high-quality")

    # Enrich content
    state["enriched_content"] = f"[{', '.join(state['tags'])}] {state['content']}"
    state["processing_log"].append(f"Enriched with tags: {state['tags']}")

    print(f"   Tags added: {state['tags']}")

    return state


def approve_content(state: GraphState) -> GraphState:
    """Approve and finalize content."""
    print("📍 Approval: Content approved for publication")

    state["final_status"] = "APPROVED"
    state["processing_log"].append("Content approved")

    print("   ✅ Status: APPROVED")

    return state


def reject_content(state: GraphState) -> GraphState:
    """Reject unsafe content."""
    print("📍 Rejection: Content rejected")

    state["final_status"] = "REJECTED"
    state["processing_log"].append("Content rejected due to safety concerns")

    print("   ❌ Status: REJECTED")

    return state


def create_graph_based_workflow():
    """Create and return a complex graph-based workflow."""
    workflow = StateGraph(GraphState)

    # Add all nodes
    workflow.add_node("analyzer", content_analyzer)
    workflow.add_node("safety_checker", safety_checker)
    workflow.add_node("quality_evaluator", quality_evaluator)
    workflow.add_node("human_review", human_review)
    workflow.add_node("content_enricher", content_enricher)
    workflow.add_node("approve", approve_content)
    workflow.add_node("reject", reject_content)

    # Set entry point
    workflow.set_entry_point("analyzer")

    # Build the graph with conditional edges
    workflow.add_edge("analyzer", "safety_checker")

    workflow.add_conditional_edges(
        "safety_checker",
        safety_router,
        {
            "quality_evaluator": "quality_evaluator",
            "reject_content": "reject"
        }
    )

    workflow.add_conditional_edges(
        "quality_evaluator",
        quality_router,
        {
            "human_review": "human_review",
            "content_enricher": "content_enricher"
        }
    )

    # Human review can loop back to itself or proceed
    workflow.add_conditional_edges(
        "human_review",
        review_router,
        {
            "human_review": "human_review",
            "content_enricher": "content_enricher"
        }
    )

    workflow.add_edge("content_enricher", "approve")
    workflow.add_edge("approve", END)
    workflow.add_edge("reject", END)

    return workflow.compile()


def run_graph_based_workflow(content: str, max_reviews: int = 2):
    """Run the graph-based workflow with given content."""
    print("\n" + "="*60)
    print("🕸️  GRAPH-BASED WORKFLOW (Content Moderation Pipeline)")
    print("="*60)
    print(f"Content: {content}")
    print(f"Max Reviews: {max_reviews}\n")

    app = create_graph_based_workflow()

    initial_state = {
        "content": content,
        "content_type": "",
        "is_safe": True,
        "quality_score": 0,
        "needs_review": False,
        "review_count": 0,
        "max_reviews": max_reviews,
        "enriched_content": "",
        "tags": [],
        "final_status": "",
        "processing_log": []
    }

    result = app.invoke(initial_state)

    print("\n" + "-"*60)
    print(f"✅ Workflow Complete!")
    print(f"Final Status: {result['final_status']}")
    print(f"Quality Score: {result['quality_score']}/10")
    print(f"Review Cycles: {result['review_count']}")

    if result["final_status"] == "APPROVED":
        print(f"Enriched Content: {result['enriched_content']}")

    print("\n📋 Processing Log:")
    for log in result["processing_log"]:
        print(f"   - {log}")

    print("="*60 + "\n")

    return result


if __name__ == "__main__":
    # Example usage - test different scenarios
    print("Testing different scenarios:\n")

    # Scenario 1: Safe, good quality content
    run_graph_based_workflow("This is a high-quality text article about machine learning and AI", max_reviews=2)

    # Scenario 2: Safe but low quality (triggers review loop)
    run_graph_based_workflow("Short text", max_reviews=2)

    # Scenario 3: Unsafe content (rejected)
    run_graph_based_workflow("This is spam and malicious content", max_reviews=2)
