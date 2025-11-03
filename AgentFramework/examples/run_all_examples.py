"""
Run all agent examples to demonstrate the different frameworks.
"""

import sys
import os

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from langchain_core.messages import HumanMessage


def run_core_reasoning_examples():
    """Run Core Reasoning agent examples."""
    print("\n" + "="*70)
    print("CORE REASONING AGENTS")
    print("="*70)

    # ReAct Agent
    print("\n1. ReAct Agent (Reasoning + Acting)")
    print("-" * 70)
    try:
        from core_reasoning.react_agent import create_react_agent
        agent = create_react_agent()
        result = agent.invoke({
            "messages": [HumanMessage(content="What is 15 * 23?")],
            "iterations": 0
        })
        print(f"✅ ReAct agent executed successfully")
        print(f"   Result: {result['messages'][-1].content[:100]}...")
    except Exception as e:
        print(f"❌ Error: {str(e)}")

    # Self-Ask Agent
    print("\n2. Self-Ask Agent (Question Decomposition)")
    print("-" * 70)
    try:
        from core_reasoning.self_ask_agent import create_self_ask_agent
        agent = create_self_ask_agent()
        result = agent.invoke({
            "messages": [HumanMessage(content="What is the capital of France?")],
            "original_question": "",
            "sub_questions": [],
            "intermediate_answers": [],
            "iterations": 0
        })
        print(f"✅ Self-Ask agent executed successfully")
        print(f"   Sub-questions asked: {len(result.get('sub_questions', []))}")
    except Exception as e:
        print(f"❌ Error: {str(e)}")

    # Plan-Execute Agent
    print("\n3. Plan-Execute Agent (Planning then Execution)")
    print("-" * 70)
    try:
        from core_reasoning.plan_execute_agent import create_plan_execute_agent
        agent = create_plan_execute_agent()
        result = agent.invoke({
            "messages": [HumanMessage(content="Create a simple todo list app")],
            "task": "",
            "plan": [],
            "current_step": 0,
            "step_results": [],
            "final_response": ""
        })
        print(f"✅ Plan-Execute agent executed successfully")
        print(f"   Steps in plan: {len(result.get('plan', []))}")
    except Exception as e:
        print(f"❌ Error: {str(e)}")


def run_reflective_examples():
    """Run Reflective/Evaluative agent examples."""
    print("\n" + "="*70)
    print("REFLECTIVE / EVALUATIVE AGENTS")
    print("="*70)

    # Reflection Agent
    print("\n1. Reflection Agent (Self-Improvement)")
    print("-" * 70)
    try:
        from reflective.reflection_agent import create_reflection_agent
        agent = create_reflection_agent(max_iterations=2)
        result = agent.invoke({
            "messages": [HumanMessage(content="Explain neural networks simply")],
            "task": "",
            "current_response": "",
            "reflections": [],
            "iteration": 0,
            "max_iterations": 2
        })
        print(f"✅ Reflection agent executed successfully")
        print(f"   Reflections made: {len(result.get('reflections', []))}")
    except Exception as e:
        print(f"❌ Error: {str(e)}")

    # Critic Agent
    print("\n2. Critic Agent (Generator + Critic)")
    print("-" * 70)
    try:
        from reflective.critic_agent import create_critic_agent
        agent = create_critic_agent(max_iterations=2)
        result = agent.invoke({
            "messages": [HumanMessage(content="Write about AI benefits")],
            "task": "",
            "generated_output": "",
            "critique": {},
            "iteration": 0,
            "max_iterations": 2,
            "is_approved": False
        })
        print(f"✅ Critic agent executed successfully")
        print(f"   Approved: {result.get('is_approved', False)}")
    except Exception as e:
        print(f"❌ Error: {str(e)}")

    # Reflexion Agent
    print("\n3. Reflexion Agent (Learning from Failures)")
    print("-" * 70)
    try:
        from reflective.reflexion_agent import create_reflexion_agent
        agent = create_reflexion_agent(max_iterations=2)
        result = agent.invoke({
            "messages": [HumanMessage(content="Solve: 2 + 2 * 2 = ?")],
            "task": "",
            "attempts": [],
            "reflections": [],
            "current_attempt": "",
            "iteration": 0,
            "max_iterations": 2,
            "success": False
        })
        print(f"✅ Reflexion agent executed successfully")
        print(f"   Attempts: {len(result.get('attempts', []))}")
        print(f"   Success: {result.get('success', False)}")
    except Exception as e:
        print(f"❌ Error: {str(e)}")


def run_goal_planning_examples():
    """Run Goal/Planning agent examples."""
    print("\n" + "="*70)
    print("GOAL / PLANNING AGENTS")
    print("="*70)

    # Goal-Driven Agent
    print("\n1. Goal-Driven Agent (Hierarchical Goals)")
    print("-" * 70)
    try:
        from goal_planning.goal_driven_agent import create_goal_driven_agent
        agent = create_goal_driven_agent()
        result = agent.invoke({
            "messages": [HumanMessage(content="Organize a small event")],
            "main_goal": "",
            "goal_hierarchy": {},
            "current_goal": "",
            "completed_goals": [],
            "action_history": [],
            "iteration": 0
        })
        print(f"✅ Goal-Driven agent executed successfully")
        print(f"   Goals completed: {len(result.get('completed_goals', []))}")
    except Exception as e:
        print(f"❌ Error: {str(e)}")

    # Tree of Thought Agent
    print("\n2. Tree of Thought Agent (Multiple Reasoning Paths)")
    print("-" * 70)
    try:
        from goal_planning.tree_of_thought_agent import create_tree_of_thought_agent
        agent = create_tree_of_thought_agent(max_depth=2, breadth=2)
        result = agent.invoke({
            "messages": [HumanMessage(content="How to improve productivity?")],
            "problem": "",
            "thought_tree": [],
            "current_thoughts": [],
            "best_path": [],
            "max_depth": 2,
            "breadth": 2,
            "iteration": 0
        })
        print(f"✅ Tree of Thought agent executed successfully")
        print(f"   Thoughts explored: {len(result.get('thought_tree', []))}")
    except Exception as e:
        print(f"❌ Error: {str(e)}")


def run_orchestration_examples():
    """Run Orchestration/Multi-Agent examples."""
    print("\n" + "="*70)
    print("ORCHESTRATION / MULTI-AGENT SYSTEMS")
    print("="*70)

    # Supervisor Agent
    print("\n1. Supervisor Agent (Coordinator + Workers)")
    print("-" * 70)
    try:
        from orchestration.supervisor_agent import create_supervisor_agent
        agent = create_supervisor_agent()
        result = agent.invoke({
            "messages": [HumanMessage(content="Research and summarize solar energy")],
            "task": "",
            "next_worker": "",
            "work_results": {},
            "iteration": 0
        })
        print(f"✅ Supervisor agent executed successfully")
        print(f"   Workers used: {len(result.get('work_results', {}))}")
    except Exception as e:
        print(f"❌ Error: {str(e)}")

    # Router Agent
    print("\n2. Router Agent (Task-Based Routing)")
    print("-" * 70)
    try:
        from orchestration.router_agent import create_router_agent
        agent = create_router_agent()
        result = agent.invoke({
            "messages": [HumanMessage(content="Calculate 25% of 200")],
            "task": "",
            "task_type": "",
            "result": ""
        })
        print(f"✅ Router agent executed successfully")
        print(f"   Routed to: {result.get('task_type', 'unknown')}")
    except Exception as e:
        print(f"❌ Error: {str(e)}")

    # HITL Agent
    print("\n3. HITL Agent (Human-in-the-Loop)")
    print("-" * 70)
    try:
        from orchestration.hitl_agent import create_hitl_agent
        agent = create_hitl_agent()
        result = agent.invoke({
            "messages": [HumanMessage(content="Create a simple plan")],
            "task": "",
            "current_step": 0,
            "plan": [],
            "human_feedback": [],
            "waiting_for_human": False,
            "approved": False
        })
        print(f"✅ HITL agent executed successfully")
        print(f"   Human interactions: {len(result.get('human_feedback', []))}")
    except Exception as e:
        print(f"❌ Error: {str(e)}")


def main():
    """Run all examples."""
    print("\n" + "="*70)
    print("MODERN AI AGENT FRAMEWORKS - COMPREHENSIVE DEMO")
    print("="*70)
    print("\nRunning all agent examples...")
    print("(Abbreviated outputs for overview - run individual agents for details)")

    try:
        run_core_reasoning_examples()
        run_reflective_examples()
        run_goal_planning_examples()
        run_orchestration_examples()

        print("\n" + "="*70)
        print("SUMMARY")
        print("="*70)
        print("""
All agent frameworks have been demonstrated:

1. Core Reasoning:
   - ReAct: Reasoning + Acting pattern
   - Self-Ask: Question decomposition
   - Plan-Execute: Planning then execution

2. Reflective / Evaluative:
   - Reflection: Self-improvement loop
   - Critic: Separate generator and critic
   - Reflexion: Learning from failures

3. Goal / Planning:
   - Goal-Driven: Hierarchical goal decomposition
   - Tree of Thought: Multiple reasoning paths

4. Orchestration / Multi-Agent:
   - Supervisor: Coordinator with worker agents
   - Router: Task-based routing to specialists
   - HITL: Human-in-the-loop approval

To run individual agents with detailed output:
- python core_reasoning/react_agent.py
- python reflective/reflection_agent.py
- etc.
        """)

    except Exception as e:
        print(f"\n❌ Error running examples: {str(e)}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    # Check for required environment variables
    if not os.getenv("OPENAI_API_KEY"):
        print("\n⚠️  WARNING: OPENAI_API_KEY not set!")
        print("Please set your API key in a .env file or environment variable.")
        print("Example: export OPENAI_API_KEY='your-key-here'\n")
        sys.exit(1)

    main()
