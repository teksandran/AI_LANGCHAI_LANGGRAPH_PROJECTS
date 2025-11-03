"""
Main Entry Point for LangGraph Advanced Constructs
Demonstrates all graph patterns with examples
"""

import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Import all graph implementations
from state_graph_example import create_state_graph, create_advanced_router_graph
from subgraph_nested_example import create_nested_graph, create_dynamic_subgraph_router
from react_graph import create_react_graph, create_advanced_react_graph
from plan_execute_graph import create_plan_execute_graph
from reflection_graph import create_reflection_graph, create_multi_reviewer_graph
from multi_agent_graph import create_multi_agent_graph, create_dynamic_multi_agent_graph
from event_driven_hitl_graph import create_event_driven_graph, create_hitl_graph, create_advanced_hitl_graph
from tool_orchestration_memory_graph import (
    create_tool_orchestration_graph,
    create_memory_augmented_graph,
    create_episodic_memory_graph
)
from evaluator_rag_supervisor_graph import (
    create_evaluator_graph,
    create_rag_graph,
    create_supervisor_graph
)

from langchain_core.messages import HumanMessage, AIMessage


def print_section(title):
    """Print a formatted section header"""
    print("\n" + "=" * 70)
    print(f"  {title}")
    print("=" * 70 + "\n")


def run_all_examples():
    """Run all graph pattern examples"""

    print("\n" + "#" * 70)
    print("#" + " " * 68 + "#")
    print("#" + "  LangGraph Advanced Constructs - Comprehensive Examples".center(68) + "#")
    print("#" + " " * 68 + "#")
    print("#" * 70)

    # 1. StateGraph with Conditional Routing
    print_section("1. StateGraph with Conditional Routing")
    try:
        graph = create_state_graph()
        result = graph.invoke({
            "messages": [HumanMessage(content="What is the weather today?")],
            "current_step": "start",
            "confidence": 0.0,
            "next_action": ""
        })
        print("✓ StateGraph executed successfully")
        print(f"  - Final step: {result.get('current_step', 'N/A')}")
        print(f"  - Confidence: {result.get('confidence', 0.0)}")
    except Exception as e:
        print(f"✗ Error: {str(e)}")

    # 2. Advanced Router Graph
    print_section("2. Advanced Router Graph")
    try:
        graph = create_advanced_router_graph()
        result = graph.invoke({
            "messages": [HumanMessage(content="Complex task")],
            "category": "",
            "priority": "",
            "complexity": 0
        })
        print("✓ Advanced Router executed successfully")
        print(f"  - Category: {result.get('category', 'N/A')}")
        print(f"  - Priority: {result.get('priority', 'N/A')}")
        print(f"  - Complexity: {result.get('complexity', 0)}")
    except Exception as e:
        print(f"✗ Error: {str(e)}")

    # 3. Nested Graph with SubGraphs
    print_section("3. Nested Graph with SubGraphs")
    try:
        graph = create_nested_graph()
        result = graph.invoke({
            "messages": [],
            "sub_results": [],
            "final_output": ""
        })
        print("✓ Nested Graph executed successfully")
        print(f"  - SubGraph results: {len(result.get('sub_results', []))}")
        print(f"  - Final output length: {len(result.get('final_output', ''))}")
    except Exception as e:
        print(f"✗ Error: {str(e)}")

    # 4. ReAct Graph
    print_section("4. ReAct (Reasoning + Acting) Graph")
    try:
        graph = create_react_graph()
        result = graph.invoke({
            "messages": [HumanMessage(content="What is 15 * 23?")],
            "current_thought": "",
            "current_action": "",
            "observation": "",
            "iterations": 0,
            "max_iterations": 3,
            "final_answer": ""
        })
        print("✓ ReAct Graph executed successfully")
        print(f"  - Iterations: {result.get('iterations', 0)}")
        print(f"  - Final answer: {result.get('final_answer', 'N/A')}")
    except Exception as e:
        print(f"✗ Error: {str(e)}")

    # 5. Plan-and-Execute Graph
    print_section("5. Plan-and-Execute Graph")
    try:
        graph = create_plan_execute_graph()
        result = graph.invoke({
            "messages": [HumanMessage(content="Research and summarize LangGraph")],
            "original_task": "Research and summarize LangGraph",
            "plan": [],
            "executed_steps": [],
            "current_step_index": 0,
            "observations": [],
            "replanning_count": 0,
            "final_output": ""
        })
        print("✓ Plan-and-Execute Graph executed successfully")
        print(f"  - Steps executed: {len(result.get('executed_steps', []))}")
        print(f"  - Replanning count: {result.get('replanning_count', 0)}")
    except Exception as e:
        print(f"✗ Error: {str(e)}")

    # 6. Reflection Graph
    print_section("6. Reflection Graph (Generate-Reflect-Revise)")
    try:
        graph = create_reflection_graph()
        result = graph.invoke({
            "messages": [],
            "task": "Write a brief explanation of graph-based AI workflows",
            "draft": "",
            "reflection": "",
            "revision_count": 0,
            "max_revisions": 2,
            "final_output": "",
            "quality_score": 0.0
        })
        print("✓ Reflection Graph executed successfully")
        print(f"  - Revisions: {result.get('revision_count', 0)}")
        print(f"  - Quality score: {result.get('quality_score', 0.0):.1f}/10")
    except Exception as e:
        print(f"✗ Error: {str(e)}")

    # 7. Multi-Agent Collaboration Graph
    print_section("7. Multi-Agent Collaboration Graph")
    try:
        graph = create_multi_agent_graph()
        result = graph.invoke({
            "messages": [],
            "task": "Create a guide about LangGraph",
            "current_agent": "",
            "researcher_output": "",
            "analyst_output": "",
            "writer_output": "",
            "reviewer_output": "",
            "iterations": 0,
            "final_output": ""
        })
        print("✓ Multi-Agent Graph executed successfully")
        print(f"  - Agents involved: 4 (Researcher, Analyst, Writer, Reviewer)")
        print(f"  - Total iterations: {result.get('iterations', 0)}")
    except Exception as e:
        print(f"✗ Error: {str(e)}")

    # 8. Event-Driven Graph
    print_section("8. Event-Driven Graph")
    try:
        graph = create_event_driven_graph()
        result = graph.invoke({
            "messages": [],
            "events": [],
            "current_event": {},
            "event_type": "",
            "handlers_executed": [],
            "processing_complete": False
        })
        print("✓ Event-Driven Graph executed successfully")
        print(f"  - Events processed: {len(result.get('handlers_executed', []))}")
        print(f"  - Handlers: {', '.join(result.get('handlers_executed', []))}")
    except Exception as e:
        print(f"✗ Error: {str(e)}")

    # 9. Human-in-the-Loop Graph
    print_section("9. Human-in-the-Loop (HITL) Graph")
    try:
        graph = create_hitl_graph()
        result = graph.invoke({
            "messages": [],
            "task": "Draft a technical specification",
            "ai_proposal": "",
            "human_feedback": "",
            "approval_required": False,
            "approved": False,
            "revision_count": 0,
            "final_output": ""
        })
        print("✓ HITL Graph executed successfully")
        print(f"  - Revisions: {result.get('revision_count', 0)}")
        print(f"  - Approved: {result.get('approved', False)}")
    except Exception as e:
        print(f"✗ Error: {str(e)}")

    # 10. Tool Orchestration Graph
    print_section("10. Tool Orchestration Graph")
    try:
        graph = create_tool_orchestration_graph()
        result = graph.invoke({
            "messages": [],
            "task": "Search for information about Python and calculate 42 * 3",
            "tool_plan": [],
            "tool_results": {},
            "current_tool_index": 0,
            "orchestration_complete": False
        })
        print("✓ Tool Orchestration Graph executed successfully")
        print(f"  - Tools executed: {len(result.get('tool_results', {}))}")
        print(f"  - Tool results: {list(result.get('tool_results', {}).keys())}")
    except Exception as e:
        print(f"✗ Error: {str(e)}")

    # 11. Memory-Augmented Graph
    print_section("11. Memory-Augmented Graph")
    try:
        graph = create_memory_augmented_graph()
        result = graph.invoke({
            "messages": [],
            "task": "Explain graph concepts",
            "short_term_memory": ["Previous: Learned about LangGraph"],
            "long_term_memory": {
                "Graph basics": "Graphs consist of nodes and edges",
                "LangGraph": "Framework for building stateful apps"
            },
            "context_retrieved": "",
            "current_step": "",
            "final_output": ""
        })
        print("✓ Memory-Augmented Graph executed successfully")
        print(f"  - Short-term memory items: {len(result.get('short_term_memory', []))}")
        print(f"  - Long-term memory items: {len(result.get('long_term_memory', {}))}")
    except Exception as e:
        print(f"✗ Error: {str(e)}")

    # 12. Evaluator Graph
    print_section("12. Evaluator Graph")
    try:
        graph = create_evaluator_graph()
        result = graph.invoke({
            "messages": [],
            "content_to_evaluate": "",
            "evaluation_criteria": ["accuracy", "completeness", "clarity"],
            "evaluations": {},
            "overall_score": 0.0,
            "passed": False,
            "feedback": ""
        })
        print("✓ Evaluator Graph executed successfully")
        print(f"  - Overall score: {result.get('overall_score', 0.0):.1f}/10")
        print(f"  - Passed: {result.get('passed', False)}")
        print(f"  - Criteria evaluated: {list(result.get('evaluations', {}).keys())}")
    except Exception as e:
        print(f"✗ Error: {str(e)}")

    # 13. RAG (Retrieval-Augmented Generation) Graph
    print_section("13. RAG Graph")
    try:
        graph = create_rag_graph()
        result = graph.invoke({
            "messages": [],
            "query": "What is LangGraph?",
            "retrieved_docs": [],
            "context": "",
            "generated_response": "",
            "sources": []
        })
        print("✓ RAG Graph executed successfully")
        print(f"  - Documents retrieved: {len(result.get('retrieved_docs', []))}")
        print(f"  - Sources: {', '.join(result.get('sources', []))}")
        print(f"  - Response length: {len(result.get('generated_response', ''))} chars")
    except Exception as e:
        print(f"✗ Error: {str(e)}")

    # 14. Supervisor Graph
    print_section("14. Supervisor Graph")
    try:
        graph = create_supervisor_graph()
        result = graph.invoke({
            "messages": [],
            "task": "Create a technical document about AI agents",
            "assigned_worker": "",
            "worker_outputs": {},
            "supervisor_decision": "",
            "task_complete": False,
            "final_result": ""
        })
        print("✓ Supervisor Graph executed successfully")
        print(f"  - Task complete: {result.get('task_complete', False)}")
        print(f"  - Workers used: {', '.join(result.get('worker_outputs', {}).keys())}")
    except Exception as e:
        print(f"✗ Error: {str(e)}")

    # Summary
    print_section("Summary")
    print("""
All LangGraph Advanced Constructs have been demonstrated:

✓ StateGraph - Basic graph with conditional routing
✓ ConditionalEdge/RouterEdge - Dynamic routing based on state
✓ SubGraph/NestedGraph - Composable graph hierarchies
✓ ReActGraph - Reasoning and acting pattern
✓ PlanAndExecuteGraph - Planning and execution separation
✓ ReflectionGraph - Self-improvement through reflection
✓ MultiAgentGraph - Collaborative multi-agent systems
✓ EventDrivenGraph - Event-based reactive systems
✓ HumanInLoopGraph - Human approval workflows
✓ ToolOrchestrationGraph - Intelligent tool selection and execution
✓ MemoryAugmentedGraph - Context-aware processing with memory
✓ EvaluatorGraph - Quality assessment and validation
✓ RAGGraph - Retrieval-augmented generation
✓ SupervisorGraph - Hierarchical task management

Each pattern is implemented as a working example in separate files.
""")

    print("\n" + "#" * 70)
    print("#" + "  All Examples Completed Successfully!".center(68) + "#")
    print("#" * 70 + "\n")


def interactive_menu():
    """Interactive menu to run individual examples"""
    examples = {
        "1": ("StateGraph", create_state_graph),
        "2": ("Router Graph", create_advanced_router_graph),
        "3": ("Nested Graph", create_nested_graph),
        "4": ("ReAct Graph", create_react_graph),
        "5": ("Plan-Execute Graph", create_plan_execute_graph),
        "6": ("Reflection Graph", create_reflection_graph),
        "7": ("Multi-Agent Graph", create_multi_agent_graph),
        "8": ("Event-Driven Graph", create_event_driven_graph),
        "9": ("HITL Graph", create_hitl_graph),
        "10": ("Tool Orchestration", create_tool_orchestration_graph),
        "11": ("Memory-Augmented", create_memory_augmented_graph),
        "12": ("Evaluator Graph", create_evaluator_graph),
        "13": ("RAG Graph", create_rag_graph),
        "14": ("Supervisor Graph", create_supervisor_graph),
    }

    print("\n" + "=" * 70)
    print("  LangGraph Advanced Constructs - Interactive Menu")
    print("=" * 70)
    print("\nAvailable Examples:")

    for key, (name, _) in examples.items():
        print(f"  {key}. {name}")

    print(f"  15. Run ALL examples")
    print(f"  0. Exit")

    choice = input("\nSelect an example (0-15): ").strip()

    if choice == "0":
        print("\nGoodbye!")
        return False
    elif choice == "15":
        run_all_examples()
    elif choice in examples:
        name, create_func = examples[choice]
        print(f"\nRunning {name}...")
        try:
            graph = create_func()
            print(f"✓ {name} created successfully!")
            print(f"  Graph type: {type(graph).__name__}")
        except Exception as e:
            print(f"✗ Error creating {name}: {str(e)}")
    else:
        print("\nInvalid choice!")

    return True


if __name__ == "__main__":
    import sys

    # Check if running in interactive mode
    if len(sys.argv) > 1 and sys.argv[1] == "--all":
        # Run all examples non-interactively
        run_all_examples()
    elif len(sys.argv) > 1 and sys.argv[1] == "--help":
        print("""
LangGraph Advanced Constructs - Main Entry Point

Usage:
  python main.py              # Interactive menu
  python main.py --all        # Run all examples
  python main.py --help       # Show this help

Features:
  - 14+ advanced graph patterns
  - Interactive and batch execution modes
  - Comprehensive examples of LangGraph capabilities
        """)
    else:
        # Interactive mode
        print("\nWelcome to LangGraph Advanced Constructs!")
        print("Note: Make sure OPENAI_API_KEY is set in your .env file\n")

        while interactive_menu():
            input("\nPress Enter to continue...")
