"""
EvaluatorGraph - Quality assessment and validation
Demonstrates: Multi-dimensional evaluation, scoring, quality gates
"""

from typing import TypedDict, Literal
from langgraph.graph import StateGraph, END

# Define state
class EvaluatorState(TypedDict):
    content: str
    content_type: str
    evaluation_criteria: list[str]
    scores: dict[str, float]
    feedback: dict[str, str]
    overall_score: float
    quality_gate_passed: bool
    recommendations: list[str]

# Node functions
def content_analyzer_node(state: EvaluatorState) -> EvaluatorState:
    """Analyze content and determine evaluation criteria"""
    print(f"\n📋 CONTENT ANALYZER: Analyzing content...")

    content = state["content"]
    content_type = state.get("content_type", "general")

    # Determine evaluation criteria based on content type
    if content_type == "code":
        criteria = [
            "correctness",
            "readability",
            "efficiency",
            "documentation",
            "best_practices"
        ]
    elif content_type == "writing":
        criteria = [
            "clarity",
            "grammar",
            "coherence",
            "engagement",
            "accuracy"
        ]
    elif content_type == "design":
        criteria = [
            "aesthetics",
            "usability",
            "consistency",
            "accessibility",
            "responsiveness"
        ]
    else:
        criteria = [
            "quality",
            "completeness",
            "relevance",
            "accuracy"
        ]

    print(f"   Content type: {content_type}")
    print(f"   Evaluation criteria: {', '.join(criteria)}")

    return {
        **state,
        "evaluation_criteria": criteria,
        "scores": {},
        "feedback": {}
    }

def correctness_evaluator_node(state: EvaluatorState) -> EvaluatorState:
    """Evaluate correctness/accuracy"""
    print(f"\n✓ CORRECTNESS EVALUATOR:")

    content = state["content"]
    criteria = state["evaluation_criteria"]

    # Only evaluate if relevant
    if "correctness" in criteria or "accuracy" in criteria:
        # Simulate evaluation
        score = 0.85 if len(content) > 50 else 0.60
        feedback = "Logic appears sound" if score > 0.7 else "Some logical issues detected"

        criterion = "correctness" if "correctness" in criteria else "accuracy"

        print(f"   {criterion}: {score:.2f} - {feedback}")

        return {
            **state,
            "scores": {**state["scores"], criterion: score},
            "feedback": {**state["feedback"], criterion: feedback}
        }

    return state

def readability_evaluator_node(state: EvaluatorState) -> EvaluatorState:
    """Evaluate readability/clarity"""
    print(f"\n📖 READABILITY EVALUATOR:")

    content = state["content"]
    criteria = state["evaluation_criteria"]

    # Check for relevant criteria
    criterion = None
    if "readability" in criteria:
        criterion = "readability"
    elif "clarity" in criteria:
        criterion = "clarity"

    if criterion:
        # Simulate evaluation based on content characteristics
        words = content.split()
        avg_word_length = sum(len(word) for word in words) / len(words) if words else 0

        # Simple heuristic: prefer moderate word length
        if 4 <= avg_word_length <= 7:
            score = 0.90
            feedback = "Good readability, appropriate vocabulary"
        elif avg_word_length < 4:
            score = 0.70
            feedback = "Very simple language, could be more sophisticated"
        else:
            score = 0.65
            feedback = "Complex language, could be simplified"

        print(f"   {criterion}: {score:.2f} - {feedback}")

        return {
            **state,
            "scores": {**state["scores"], criterion: score},
            "feedback": {**state["feedback"], criterion: feedback}
        }

    return state

def structure_evaluator_node(state: EvaluatorState) -> EvaluatorState:
    """Evaluate structure/organization"""
    print(f"\n🏗️  STRUCTURE EVALUATOR:")

    content = state["content"]
    criteria = state["evaluation_criteria"]

    # Check for relevant criteria
    criterion = None
    if "coherence" in criteria:
        criterion = "coherence"
    elif "best_practices" in criteria:
        criterion = "best_practices"
    elif "consistency" in criteria:
        criterion = "consistency"

    if criterion:
        # Simulate evaluation
        has_structure = any(marker in content for marker in ["\n\n", "  ", "def ", "class ", "function"])
        score = 0.85 if has_structure else 0.60
        feedback = "Well-structured" if score > 0.7 else "Could benefit from better organization"

        print(f"   {criterion}: {score:.2f} - {feedback}")

        return {
            **state,
            "scores": {**state["scores"], criterion: score},
            "feedback": {**state["feedback"], criterion: feedback}
        }

    return state

def completeness_evaluator_node(state: EvaluatorState) -> EvaluatorState:
    """Evaluate completeness"""
    print(f"\n📝 COMPLETENESS EVALUATOR:")

    content = state["content"]
    criteria = state["evaluation_criteria"]

    # Check for relevant criteria
    criterion = None
    if "completeness" in criteria:
        criterion = "completeness"
    elif "documentation" in criteria:
        criterion = "documentation"

    if criterion:
        # Simulate evaluation based on length and content
        score = min(len(content) / 200, 1.0) * 0.9  # Longer content scores higher
        feedback = "Comprehensive" if score > 0.7 else "Could include more detail"

        print(f"   {criterion}: {score:.2f} - {feedback}")

        return {
            **state,
            "scores": {**state["scores"], criterion: score},
            "feedback": {**state["feedback"], criterion: feedback}
        }

    return state

def performance_evaluator_node(state: EvaluatorState) -> EvaluatorState:
    """Evaluate performance/efficiency"""
    print(f"\n⚡ PERFORMANCE EVALUATOR:")

    content = state["content"]
    criteria = state["evaluation_criteria"]

    # Check for relevant criteria
    if "efficiency" in criteria or "usability" in criteria:
        criterion = "efficiency" if "efficiency" in criteria else "usability"

        # Simulate performance analysis
        has_loops = any(keyword in content for keyword in ["for ", "while ", "loop"])
        has_optimization = any(keyword in content for keyword in ["cache", "optimize", "efficient"])

        if has_optimization:
            score = 0.90
            feedback = "Well-optimized approach"
        elif has_loops:
            score = 0.75
            feedback = "Functional but could be optimized"
        else:
            score = 0.80
            feedback = "Standard implementation"

        print(f"   {criterion}: {score:.2f} - {feedback}")

        return {
            **state,
            "scores": {**state["scores"], criterion: score},
            "feedback": {**state["feedback"], criterion: feedback}
        }

    return state

def aggregator_node(state: EvaluatorState) -> EvaluatorState:
    """Aggregate scores and generate final evaluation"""
    print(f"\n📊 AGGREGATOR: Calculating final scores...")

    scores = state["scores"]

    # Calculate overall score
    if scores:
        overall_score = sum(scores.values()) / len(scores)
    else:
        overall_score = 0.0

    # Determine if quality gate passed (threshold: 0.70)
    quality_gate_passed = overall_score >= 0.70

    # Generate recommendations
    recommendations = []
    for criterion, score in scores.items():
        if score < 0.70:
            recommendations.append(f"Improve {criterion}: {state['feedback'][criterion]}")

    if not recommendations:
        recommendations.append("Excellent work! All criteria met.")

    print(f"   Overall score: {overall_score:.2f}")
    print(f"   Quality gate: {'✓ PASSED' if quality_gate_passed else '✗ FAILED'}")

    return {
        **state,
        "overall_score": overall_score,
        "quality_gate_passed": quality_gate_passed,
        "recommendations": recommendations
    }

# Build the graph
def create_evaluator_graph() -> StateGraph:
    """Create evaluator graph"""
    workflow = StateGraph(EvaluatorState)

    # Add nodes
    workflow.add_node("content_analyzer", content_analyzer_node)
    workflow.add_node("correctness_evaluator", correctness_evaluator_node)
    workflow.add_node("readability_evaluator", readability_evaluator_node)
    workflow.add_node("structure_evaluator", structure_evaluator_node)
    workflow.add_node("completeness_evaluator", completeness_evaluator_node)
    workflow.add_node("performance_evaluator", performance_evaluator_node)
    workflow.add_node("aggregator", aggregator_node)

    # Set entry point
    workflow.set_entry_point("content_analyzer")

    # Sequential evaluation (could also be parallel)
    workflow.add_edge("content_analyzer", "correctness_evaluator")
    workflow.add_edge("correctness_evaluator", "readability_evaluator")
    workflow.add_edge("readability_evaluator", "structure_evaluator")
    workflow.add_edge("structure_evaluator", "completeness_evaluator")
    workflow.add_edge("completeness_evaluator", "performance_evaluator")
    workflow.add_edge("performance_evaluator", "aggregator")
    workflow.add_edge("aggregator", END)

    return workflow.compile()

# Example usage
if __name__ == "__main__":
    print("=" * 70)
    print("EvaluatorGraph Example - Quality Assessment")
    print("=" * 70)

    app = create_evaluator_graph()

    # Test cases
    test_cases = [
        {
            "content": """
def calculate_fibonacci(n):
    '''Calculate nth Fibonacci number using dynamic programming'''
    if n <= 1:
        return n

    # Use memoization for efficiency
    fib = [0, 1]
    for i in range(2, n + 1):
        fib.append(fib[i-1] + fib[i-2])

    return fib[n]
""",
            "content_type": "code"
        },
        {
            "content": "This is a very brief article. It lacks detail.",
            "content_type": "writing"
        },
        {
            "content": """
The implementation of machine learning algorithms requires careful consideration
of multiple factors including data preprocessing, model selection, hyperparameter
tuning, and validation strategies. A comprehensive approach ensures robust and
reliable results that can be deployed in production environments with confidence.
""",
            "content_type": "writing"
        }
    ]

    for i, test_case in enumerate(test_cases, 1):
        print(f"\n{'=' * 70}")
        print(f"Evaluation {i} - Type: {test_case['content_type']}")
        print(f"{'=' * 70}")

        initial_state: EvaluatorState = {
            "content": test_case["content"],
            "content_type": test_case["content_type"],
            "evaluation_criteria": [],
            "scores": {},
            "feedback": {},
            "overall_score": 0.0,
            "quality_gate_passed": False,
            "recommendations": []
        }

        final_state = app.invoke(initial_state)

        print(f"\n" + "─" * 70)
        print("EVALUATION REPORT")
        print("─" * 70)
        print(f"Overall Score: {final_state['overall_score']:.2f}/1.00")
        print(f"Quality Gate: {'✓ PASSED' if final_state['quality_gate_passed'] else '✗ FAILED'}")
        print(f"\nDetailed Scores:")
        for criterion, score in final_state['scores'].items():
            print(f"  • {criterion}: {score:.2f} - {final_state['feedback'][criterion]}")
        print(f"\nRecommendations:")
        for rec in final_state['recommendations']:
            print(f"  • {rec}")
