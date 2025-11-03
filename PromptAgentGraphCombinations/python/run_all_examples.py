"""
Run All Examples Script

This script runs all the examples sequentially to demonstrate each pattern.

Usage: python run_all_examples.py
"""

import sys
import importlib.util
from pathlib import Path

def run_example(example_path: Path, example_name: str):
    """Run a single example."""
    print("\n" + "=" * 100)
    print(f"RUNNING: {example_name}")
    print("=" * 100)

    try:
        # Import and run the example
        spec = importlib.util.spec_from_file_location("example", example_path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)

        # Run main if it exists
        if hasattr(module, "main"):
            module.main()

        print(f"\n✅ {example_name} completed successfully")

    except Exception as e:
        print(f"\n❌ {example_name} failed: {e}")
        return False

    return True


def main():
    """Run all examples."""
    examples_dir = Path(__file__).parent / "examples"

    examples = [
        ("01_react_tool_orchestration.py", "ReAct Agent with Tool Orchestration"),
        ("02_plan_and_execute.py", "Plan and Execute Agent"),
        ("03_reflection_agent.py", "Reflection Agent"),
        ("04_rag_retrieval.py", "RAG (Retrieval-Augmented Generation)"),
        ("05_router_conditional.py", "Router Agent with Conditional Edges"),
        ("06_supervisor_multiagent.py", "Supervisor Multi-Agent System"),
    ]

    print("=" * 100)
    print("🚀 RUNNING ALL EXAMPLES")
    print("=" * 100)
    print(f"\nTotal examples: {len(examples)}")
    print("This will take several minutes...\n")

    results = []

    for filename, name in examples:
        example_path = examples_dir / filename

        if not example_path.exists():
            print(f"⚠️  Example not found: {filename}")
            results.append((name, False))
            continue

        success = run_example(example_path, name)
        results.append((name, success))

        print("\n" + "-" * 100)
        input("Press Enter to continue to next example...")

    # Print summary
    print("\n" + "=" * 100)
    print("📊 SUMMARY")
    print("=" * 100)

    passed = sum(1 for _, success in results if success)
    failed = len(results) - passed

    for name, success in results:
        status = "✅ PASSED" if success else "❌ FAILED"
        print(f"{status}: {name}")

    print(f"\nTotal: {len(results)} | Passed: {passed} | Failed: {failed}")

    if failed == 0:
        print("\n🎉 All examples completed successfully!")
    else:
        print(f"\n⚠️  {failed} example(s) failed")

    sys.exit(0 if failed == 0 else 1)


if __name__ == "__main__":
    main()
