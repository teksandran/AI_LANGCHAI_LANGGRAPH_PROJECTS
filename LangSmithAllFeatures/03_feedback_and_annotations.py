"""
LangSmith Feedback and Annotations

This example demonstrates:
- Collecting user feedback on runs
- Adding annotations to traces
- Creating feedback programmatically
- Querying feedback data
"""
import config
from langsmith import Client, traceable
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage
from typing import Optional
import time
from datetime import datetime


# Initialize LangSmith client
client = Client()


@traceable(name="chatbot_with_feedback")
def chatbot(question: str, user_id: str = "demo_user") -> dict:
    """Simple chatbot that we'll collect feedback on"""
    llm = ChatOpenAI(model="gpt-3.5-turbo", temperature=0.7)

    messages = [
        SystemMessage(content="You are a friendly and helpful AI assistant."),
        HumanMessage(content=question)
    ]

    response = llm.invoke(messages)

    return {
        "question": question,
        "answer": response.content,
        "user_id": user_id,
        "timestamp": datetime.now().isoformat()
    }


def collect_feedback_on_run(run_id: str, score: float, comment: Optional[str] = None):
    """Collect feedback on a specific run"""
    feedback = client.create_feedback(
        run_id=run_id,
        key="user_rating",
        score=score,
        comment=comment
    )
    print(f"✓ Feedback recorded: Score={score}, Comment='{comment}'")
    return feedback


def add_annotation_to_run(run_id: str, annotation: str):
    """Add annotation to a run"""
    feedback = client.create_feedback(
        run_id=run_id,
        key="annotation",
        comment=annotation
    )
    print(f"✓ Annotation added: '{annotation}'")
    return feedback


def demonstrate_feedback_collection():
    """Demonstrate feedback collection workflow"""
    print("\n" + "=" * 60)
    print("Feedback Collection Demo")
    print("=" * 60)

    questions = [
        "What are the best practices for Python programming?",
        "Explain quantum computing in simple terms",
        "What's the weather like today?"
    ]

    # Simulate chatbot interactions with feedback
    for i, question in enumerate(questions, 1):
        print(f"\n{'='*60}")
        print(f"Interaction {i}: {question}")
        print(f"{'='*60}")

        # Get run_id by invoking with return_trace
        from langsmith.run_helpers import get_current_run_tree

        # Call chatbot
        result = chatbot(question)
        print(f"Answer: {result['answer'][:100]}...")

        # Give it a moment for the trace to be recorded
        time.sleep(1)

        # Get the run ID from recent runs
        runs = list(client.list_runs(
            project_name=config.LANGCHAIN_PROJECT,
            limit=1,
            execution_order=1  # Most recent first
        ))

        if runs:
            run = runs[0]
            run_id = str(run.id)

            # Simulate different types of feedback
            if i == 1:
                collect_feedback_on_run(
                    run_id,
                    score=0.9,
                    comment="Great explanation with clear examples!"
                )
                add_annotation_to_run(run_id, "High quality response")

            elif i == 2:
                collect_feedback_on_run(
                    run_id,
                    score=0.7,
                    comment="Good but could be more detailed"
                )
                add_annotation_to_run(run_id, "Needs more examples")

            else:
                collect_feedback_on_run(
                    run_id,
                    score=0.3,
                    comment="Response not relevant - I meant local weather"
                )
                add_annotation_to_run(run_id, "Misunderstood context")

        time.sleep(0.5)


def demonstrate_feedback_types():
    """Demonstrate different types of feedback"""
    print("\n" + "=" * 60)
    print("Different Feedback Types Demo")
    print("=" * 60)

    question = "Explain machine learning"
    result = chatbot(question)
    print(f"\nQuestion: {question}")
    print(f"Answer: {result['answer'][:150]}...")

    time.sleep(1)

    # Get the most recent run
    runs = list(client.list_runs(
        project_name=config.LANGCHAIN_PROJECT,
        limit=1,
        execution_order=1
    ))

    if runs:
        run_id = str(runs[0].id)

        # Different feedback dimensions
        feedback_types = [
            {"key": "accuracy", "score": 0.85, "comment": "Factually correct"},
            {"key": "clarity", "score": 0.90, "comment": "Very clear explanation"},
            {"key": "completeness", "score": 0.75, "comment": "Could add more examples"},
            {"key": "relevance", "score": 0.95, "comment": "Directly answers the question"}
        ]

        print("\n📝 Adding multiple feedback dimensions...")
        for fb in feedback_types:
            client.create_feedback(
                run_id=run_id,
                key=fb["key"],
                score=fb["score"],
                comment=fb["comment"]
            )
            print(f"  ✓ {fb['key']}: {fb['score']} - {fb['comment']}")


def query_feedback_data():
    """Query and analyze feedback data"""
    print("\n" + "=" * 60)
    print("Querying Feedback Data")
    print("=" * 60)

    # Get recent runs with feedback
    print("\n📊 Fetching runs with feedback...")

    runs = list(client.list_runs(
        project_name=config.LANGCHAIN_PROJECT,
        limit=10,
        execution_order=1
    ))

    runs_with_feedback = []
    for run in runs:
        feedbacks = list(client.list_feedback(run_ids=[str(run.id)]))
        if feedbacks:
            runs_with_feedback.append({
                "run_id": str(run.id),
                "name": run.name,
                "feedbacks": feedbacks
            })

    print(f"\nFound {len(runs_with_feedback)} runs with feedback")

    # Display feedback summary
    if runs_with_feedback:
        print("\n📋 Feedback Summary:")
        for item in runs_with_feedback[:5]:  # Show first 5
            print(f"\n  Run: {item['name']} (ID: {item['run_id'][:8]}...)")
            for fb in item['feedbacks']:
                print(f"    - {fb.key}: {fb.score} ({fb.comment})")

    # Calculate average scores
    all_scores = []
    for item in runs_with_feedback:
        for fb in item['feedbacks']:
            if fb.score is not None:
                all_scores.append(fb.score)

    if all_scores:
        avg_score = sum(all_scores) / len(all_scores)
        print(f"\n📈 Average Feedback Score: {avg_score:.2f}")
        print(f"   Total Feedbacks: {len(all_scores)}")


def demonstrate_correction_feedback():
    """Demonstrate correction feedback for improving responses"""
    print("\n" + "=" * 60)
    print("Correction Feedback Demo")
    print("=" * 60)

    question = "What is the capital of Australia?"
    result = chatbot(question)
    print(f"\nQuestion: {question}")
    print(f"Answer: {result['answer']}")

    time.sleep(1)

    runs = list(client.list_runs(
        project_name=config.LANGCHAIN_PROJECT,
        limit=1,
        execution_order=1
    ))

    if runs:
        run_id = str(runs[0].id)

        # Add correction feedback
        print("\n📝 Adding correction feedback...")
        client.create_feedback(
            run_id=run_id,
            key="correction",
            score=None,  # Corrections don't need scores
            comment="User correction: The answer should be Canberra, not Sydney",
            correction={"corrected_answer": "Canberra"}
        )
        print("✓ Correction recorded for future training")


def main():
    """Main execution function"""
    print("=" * 60)
    print("LangSmith Feedback & Annotations Demo")
    print("=" * 60)

    try:
        # Run feedback demonstrations
        demonstrate_feedback_collection()
        time.sleep(1)

        demonstrate_feedback_types()
        time.sleep(1)

        demonstrate_correction_feedback()
        time.sleep(1)

        query_feedback_data()

        print("\n" + "=" * 60)
        print("✓ All feedback demos completed!")
        print(f"Check LangSmith dashboard: {config.LANGCHAIN_PROJECT}")
        print("=" * 60)

    except Exception as e:
        print(f"\n❌ Error: {e}")
        print("Make sure your API keys are set in the .env file")


if __name__ == "__main__":
    main()
