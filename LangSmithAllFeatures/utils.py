"""
Utility functions for LangSmith integration

This module provides helper functions for common LangSmith operations:
- Getting run information
- Collecting feedback
- Querying traces
- Managing datasets
- Analyzing performance
"""
import config
from langsmith import Client
from typing import List, Dict, Optional, Any
from datetime import datetime, timedelta
import statistics


# Initialize client
client = Client()


# ============================================================================
# RUN MANAGEMENT
# ============================================================================

def get_recent_runs(limit: int = 10, project_name: Optional[str] = None) -> List[Any]:
    """Get recent runs from a project"""
    if project_name is None:
        project_name = config.LANGCHAIN_PROJECT

    runs = list(client.list_runs(
        project_name=project_name,
        limit=limit,
        execution_order=1  # Most recent first
    ))

    return runs


def get_run_by_id(run_id: str) -> Any:
    """Get a specific run by ID"""
    return client.read_run(run_id)


def get_runs_with_errors(limit: int = 10, project_name: Optional[str] = None) -> List[Any]:
    """Get runs that had errors"""
    if project_name is None:
        project_name = config.LANGCHAIN_PROJECT

    runs = get_recent_runs(limit=limit * 2, project_name=project_name)
    error_runs = [run for run in runs if run.error]

    return error_runs[:limit]


def get_runs_by_tag(tag: str, limit: int = 10, project_name: Optional[str] = None) -> List[Any]:
    """Get runs with a specific tag"""
    if project_name is None:
        project_name = config.LANGCHAIN_PROJECT

    runs = list(client.list_runs(
        project_name=project_name,
        limit=limit * 2,
        execution_order=1
    ))

    # Filter by tag
    tagged_runs = [run for run in runs if run.tags and tag in run.tags]

    return tagged_runs[:limit]


def get_runs_in_time_range(
    hours_ago: int = 1,
    limit: int = 10,
    project_name: Optional[str] = None
) -> List[Any]:
    """Get runs within a time range"""
    if project_name is None:
        project_name = config.LANGCHAIN_PROJECT

    start_time = datetime.now() - timedelta(hours=hours_ago)

    runs = list(client.list_runs(
        project_name=project_name,
        start_time=start_time,
        limit=limit
    ))

    return runs


# ============================================================================
# FEEDBACK MANAGEMENT
# ============================================================================

def add_feedback(
    run_id: str,
    key: str,
    score: Optional[float] = None,
    comment: Optional[str] = None,
    correction: Optional[Dict] = None
) -> Any:
    """Add feedback to a run"""
    return client.create_feedback(
        run_id=run_id,
        key=key,
        score=score,
        comment=comment,
        correction=correction
    )


def add_thumbs_feedback(run_id: str, thumbs_up: bool, comment: Optional[str] = None) -> Any:
    """Add thumbs up/down feedback"""
    score = 1.0 if thumbs_up else 0.0
    return add_feedback(
        run_id=run_id,
        key="user_feedback",
        score=score,
        comment=comment
    )


def add_rating_feedback(run_id: str, rating: float, comment: Optional[str] = None) -> Any:
    """Add rating feedback (0.0 to 1.0)"""
    rating = max(0.0, min(1.0, rating))  # Clamp to 0-1
    return add_feedback(
        run_id=run_id,
        key="user_rating",
        score=rating,
        comment=comment
    )


def get_feedback_for_run(run_id: str) -> List[Any]:
    """Get all feedback for a specific run"""
    return list(client.list_feedback(run_ids=[run_id]))


def get_average_feedback_score(
    key: str = "user_rating",
    limit: int = 100,
    project_name: Optional[str] = None
) -> Optional[float]:
    """Calculate average feedback score"""
    if project_name is None:
        project_name = config.LANGCHAIN_PROJECT

    runs = get_recent_runs(limit=limit, project_name=project_name)
    scores = []

    for run in runs:
        feedbacks = get_feedback_for_run(str(run.id))
        for fb in feedbacks:
            if fb.key == key and fb.score is not None:
                scores.append(fb.score)

    return statistics.mean(scores) if scores else None


# ============================================================================
# DATASET MANAGEMENT
# ============================================================================

def create_dataset(name: str, description: str = "") -> Any:
    """Create a new dataset"""
    return client.create_dataset(
        dataset_name=name,
        description=description
    )


def add_example_to_dataset(
    dataset_id: str,
    inputs: Dict,
    outputs: Dict,
    metadata: Optional[Dict] = None
) -> Any:
    """Add an example to a dataset"""
    return client.create_example(
        inputs=inputs,
        outputs=outputs,
        dataset_id=dataset_id,
        metadata=metadata
    )


def get_dataset_by_name(name: str) -> Optional[Any]:
    """Get a dataset by name"""
    datasets = list(client.list_datasets())
    for ds in datasets:
        if ds.name == name:
            return ds
    return None


def get_examples_from_dataset(dataset_id: str, limit: Optional[int] = None) -> List[Any]:
    """Get examples from a dataset"""
    examples = list(client.list_examples(dataset_id=dataset_id))
    return examples[:limit] if limit else examples


def list_all_datasets() -> List[Any]:
    """List all datasets"""
    return list(client.list_datasets())


# ============================================================================
# PERFORMANCE ANALYSIS
# ============================================================================

def analyze_performance(
    limit: int = 50,
    project_name: Optional[str] = None
) -> Dict[str, Any]:
    """Analyze performance metrics for recent runs"""
    if project_name is None:
        project_name = config.LANGCHAIN_PROJECT

    runs = get_recent_runs(limit=limit, project_name=project_name)

    # Extract metrics
    execution_times = []
    error_count = 0
    success_count = 0

    for run in runs:
        if run.error:
            error_count += 1
        else:
            success_count += 1

        if run.execution_time:
            execution_times.append(run.execution_time)

    # Calculate statistics
    analysis = {
        "total_runs": len(runs),
        "success_count": success_count,
        "error_count": error_count,
        "success_rate": success_count / len(runs) if runs else 0,
        "avg_execution_time_ms": statistics.mean(execution_times) if execution_times else None,
        "median_execution_time_ms": statistics.median(execution_times) if execution_times else None,
        "min_execution_time_ms": min(execution_times) if execution_times else None,
        "max_execution_time_ms": max(execution_times) if execution_times else None
    }

    return analysis


def print_performance_report(
    limit: int = 50,
    project_name: Optional[str] = None
):
    """Print a formatted performance report"""
    analysis = analyze_performance(limit=limit, project_name=project_name)

    print("\n" + "="*60)
    print("PERFORMANCE REPORT")
    print("="*60)
    print(f"Total Runs: {analysis['total_runs']}")
    print(f"Success: {analysis['success_count']} ({analysis['success_rate']*100:.1f}%)")
    print(f"Errors: {analysis['error_count']}")

    if analysis['avg_execution_time_ms']:
        print(f"\nExecution Time:")
        print(f"  Average: {analysis['avg_execution_time_ms']:.2f}ms")
        print(f"  Median: {analysis['median_execution_time_ms']:.2f}ms")
        print(f"  Min: {analysis['min_execution_time_ms']:.2f}ms")
        print(f"  Max: {analysis['max_execution_time_ms']:.2f}ms")

    print("="*60 + "\n")


def get_error_summary(limit: int = 10, project_name: Optional[str] = None) -> List[Dict]:
    """Get a summary of recent errors"""
    error_runs = get_runs_with_errors(limit=limit, project_name=project_name)

    summary = []
    for run in error_runs:
        summary.append({
            "run_id": str(run.id),
            "name": run.name,
            "error": run.error,
            "start_time": run.start_time
        })

    return summary


def print_error_summary(limit: int = 10, project_name: Optional[str] = None):
    """Print formatted error summary"""
    errors = get_error_summary(limit=limit, project_name=project_name)

    print("\n" + "="*60)
    print("ERROR SUMMARY")
    print("="*60)

    if not errors:
        print("No errors found!")
    else:
        for i, error in enumerate(errors, 1):
            print(f"\n{i}. {error['name']}")
            print(f"   Run ID: {error['run_id'][:16]}...")
            print(f"   Error: {error['error']}")
            print(f"   Time: {error['start_time']}")

    print("="*60 + "\n")


# ============================================================================
# CONVENIENCE FUNCTIONS
# ============================================================================

def quick_feedback(
    recent_run_index: int = 0,
    score: float = 1.0,
    comment: str = "",
    project_name: Optional[str] = None
):
    """Quickly add feedback to a recent run"""
    runs = get_recent_runs(limit=recent_run_index + 1, project_name=project_name)

    if len(runs) <= recent_run_index:
        print(f"Run at index {recent_run_index} not found")
        return None

    run = runs[recent_run_index]
    return add_rating_feedback(str(run.id), score, comment)


def get_project_stats(project_name: Optional[str] = None) -> Dict[str, Any]:
    """Get overall project statistics"""
    if project_name is None:
        project_name = config.LANGCHAIN_PROJECT

    # Get runs from last 24 hours
    runs = get_runs_in_time_range(hours_ago=24, limit=1000, project_name=project_name)

    # Count by status
    total = len(runs)
    errors = len([r for r in runs if r.error])
    success = total - errors

    # Get feedback stats
    avg_rating = get_average_feedback_score(project_name=project_name)

    return {
        "project_name": project_name,
        "runs_last_24h": total,
        "successful_runs": success,
        "failed_runs": errors,
        "average_rating": avg_rating
    }


def print_project_stats(project_name: Optional[str] = None):
    """Print project statistics"""
    stats = get_project_stats(project_name=project_name)

    print("\n" + "="*60)
    print(f"PROJECT STATISTICS: {stats['project_name']}")
    print("="*60)
    print(f"Runs (Last 24h): {stats['runs_last_24h']}")
    print(f"Successful: {stats['successful_runs']}")
    print(f"Failed: {stats['failed_runs']}")

    if stats['average_rating']:
        print(f"Average Rating: {stats['average_rating']:.2f}")

    print("="*60 + "\n")


# ============================================================================
# EXAMPLE USAGE
# ============================================================================

if __name__ == "__main__":
    print("LangSmith Utilities Demo")
    print("="*60)

    try:
        # Show project stats
        print_project_stats()

        # Show performance report
        print_performance_report(limit=20)

        # Show error summary
        print_error_summary(limit=5)

        # Show recent runs
        print("\nRecent Runs:")
        runs = get_recent_runs(limit=5)
        for i, run in enumerate(runs, 1):
            status = "❌ ERROR" if run.error else "✅ SUCCESS"
            print(f"{i}. {run.name} - {status}")

        # Show datasets
        print("\n\nAvailable Datasets:")
        datasets = list_all_datasets()
        for ds in datasets[:5]:
            print(f"  - {ds.name} (ID: {ds.id})")

        print("\n" + "="*60)
        print("Utilities demo complete!")
        print("Import these functions in your own scripts:")
        print("  from utils import add_feedback, get_recent_runs, ...")
        print("="*60)

    except Exception as e:
        print(f"Error: {e}")
        print("Make sure you have some runs in your project first!")
