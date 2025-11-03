"""
Tree of Thought (ToT) Agent Implementation
Agent explores multiple reasoning paths simultaneously and selects the best one.
"""

from typing import TypedDict, Annotated, Sequence, List, Dict
from langchain_openai import ChatOpenAI
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage, SystemMessage
from langgraph.graph import StateGraph, END
import operator
import json
from dotenv import load_dotenv

load_dotenv()


class ThoughtNode(TypedDict):
    id: str
    content: str
    parent_id: str
    depth: int
    score: float
    status: str  # 'exploring', 'promising', 'dead_end', 'solution'


class ToTState(TypedDict):
    messages: Annotated[Sequence[BaseMessage], operator.add]
    problem: str
    thought_tree: List[ThoughtNode]
    current_thoughts: List[str]
    best_path: List[str]
    max_depth: int
    breadth: int
    iteration: int


def create_tree_of_thought_agent(max_depth: int = 3, breadth: int = 3):
    """Create a Tree of Thought agent that explores multiple reasoning paths."""

    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.8)
    evaluator_llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.2)

    def generate_thoughts(state: ToTState):
        """Generate multiple thought branches from current state."""
        problem = state.get("problem", "")
        thought_tree = state.get("thought_tree", [])
        breadth = state.get("breadth", 3)

        if not problem:
            for msg in state["messages"]:
                if isinstance(msg, HumanMessage):
                    problem = msg.content
                    break

        # Get leaf nodes (thoughts to expand)
        if not thought_tree:
            # Initial thoughts
            parent_thought = f"Problem: {problem}"
            parent_id = "root"
            depth = 0
        else:
            # Find most promising unexplored thought
            promising = [t for t in thought_tree if t["status"] == "promising"]
            if not promising:
                return {"messages": [], "current_thoughts": []}

            parent = max(promising, key=lambda x: x["score"])
            parent_thought = parent["content"]
            parent_id = parent["id"]
            depth = parent["depth"]

            # Mark as exploring
            parent["status"] = "exploring"

        system_prompt = SystemMessage(content=f"""You are generating diverse reasoning paths for problem-solving.

Generate {breadth} distinct thought steps that could help solve the problem.
Each thought should:
- Take a different approach or angle
- Build on: {parent_thought}
- Be specific and actionable
- Advance towards a solution

Return JSON array:
[
    {{"thought": "First reasoning step..."}},
    {{"thought": "Alternative reasoning step..."}},
    {{"thought": "Another approach..."}}
]
""")

        prompt = f"Problem: {problem}\n\nCurrent thought: {parent_thought}\n\nGenerate {breadth} diverse next thoughts:"
        response = llm.invoke([system_prompt, HumanMessage(content=prompt)])

        # Parse thoughts
        try:
            content = response.content
            if "```json" in content:
                content = content.split("```json")[1].split("```")[0]
            elif "```" in content:
                content = content.split("```")[1].split("```")[0]

            thoughts_data = json.loads(content.strip())
            new_thoughts = [t["thought"] for t in thoughts_data if "thought" in t]
        except:
            # Fallback: split by newlines
            new_thoughts = [line.strip() for line in response.content.split("\n") if line.strip()][:breadth]

        # Add to tree
        for i, thought in enumerate(new_thoughts):
            thought_node = ThoughtNode(
                id=f"{parent_id}_c{i}",
                content=thought,
                parent_id=parent_id,
                depth=depth + 1,
                score=0.0,
                status="promising"
            )
            thought_tree.append(thought_node)

        thoughts_msg = AIMessage(
            content=f"🌳 Generated {len(new_thoughts)} new thoughts at depth {depth + 1}"
        )

        return {
            "messages": [thoughts_msg],
            "problem": problem,
            "thought_tree": thought_tree,
            "current_thoughts": new_thoughts,
            "iteration": state.get("iteration", 0) + 1
        }

    def evaluate_thoughts(state: ToTState):
        """Evaluate the quality of current thoughts."""
        thought_tree = state.get("thought_tree", [])
        problem = state.get("problem", "")

        # Get thoughts that need evaluation
        to_evaluate = [t for t in thought_tree if t["score"] == 0.0 and t["status"] == "promising"]

        if not to_evaluate:
            return {"messages": []}

        system_prompt = SystemMessage(content="""You are evaluating reasoning steps for problem-solving.

Rate each thought on:
1. Relevance: Does it address the problem?
2. Clarity: Is it clear and specific?
3. Progress: Does it move toward a solution?
4. Correctness: Is the reasoning sound?

Provide a score from 0.0 to 1.0 and brief assessment.

Format:
SCORE: X.X
ASSESSMENT: [Your assessment]
IS_SOLUTION: [true/false] - true if this solves the problem
""")

        evaluations = []
        for thought in to_evaluate:
            # Build path context
            path = []
            current = thought
            while current["parent_id"] != "root":
                path.insert(0, current["content"])
                parent = next((t for t in thought_tree if t["id"] == current["parent_id"]), None)
                if not parent:
                    break
                current = parent

            context = " → ".join(path)

            eval_prompt = f"""Problem: {problem}

Thought path: {context}

Evaluate this reasoning path:"""

            evaluation = evaluator_llm.invoke([system_prompt, HumanMessage(content=eval_prompt)])

            # Parse evaluation
            content = evaluation.content
            score = 0.5
            is_solution = False

            if "SCORE:" in content:
                try:
                    score_str = content.split("SCORE:")[1].strip().split("\n")[0]
                    score = float(score_str)
                except:
                    pass

            if "IS_SOLUTION: true" in content:
                is_solution = True

            thought["score"] = score
            if is_solution:
                thought["status"] = "solution"
            elif score < 0.3:
                thought["status"] = "dead_end"
            else:
                thought["status"] = "promising"

            evaluations.append(f"  {thought['id']}: {score:.2f} - {thought['status']}")

        eval_msg = AIMessage(
            content=f"⚖️ Evaluated {len(to_evaluate)} thoughts:\n" + "\n".join(evaluations)
        )

        return {
            "messages": [eval_msg],
            "thought_tree": thought_tree
        }

    def select_best_path(state: ToTState):
        """Select the best reasoning path found."""
        thought_tree = state.get("thought_tree", [])

        # Find solution nodes
        solutions = [t for t in thought_tree if t["status"] == "solution"]

        if solutions:
            # Pick best solution
            best_solution = max(solutions, key=lambda x: x["score"])
        else:
            # Pick highest scoring leaf
            leaves = [t for t in thought_tree if not any(
                other["parent_id"] == t["id"] for other in thought_tree
            )]
            if not leaves:
                return {"messages": [], "best_path": []}

            best_solution = max(leaves, key=lambda x: x["score"])

        # Reconstruct path
        path = []
        current = best_solution
        while current["parent_id"] != "root":
            path.insert(0, current["content"])
            parent = next((t for t in thought_tree if t["id"] == current["parent_id"]), None)
            if not parent:
                break
            current = parent

        path_msg = AIMessage(
            content=f"🏆 Best reasoning path (score: {best_solution['score']:.2f}):\n" +
                    "\n".join([f"{i+1}. {step}" for i, step in enumerate(path)])
        )

        return {
            "messages": [path_msg],
            "best_path": path
        }

    def should_continue(state: ToTState):
        """Determine if we should continue exploring."""
        thought_tree = state.get("thought_tree", [])
        max_depth = state.get("max_depth", 3)
        iteration = state.get("iteration", 0)

        # Check if we found a solution
        if any(t["status"] == "solution" for t in thought_tree):
            return "finalize"

        # Check if max depth reached
        max_current_depth = max([t["depth"] for t in thought_tree]) if thought_tree else 0
        if max_current_depth >= max_depth:
            return "finalize"

        # Check if we have promising thoughts to explore
        promising = [t for t in thought_tree if t["status"] == "promising"]
        if not promising:
            return "finalize"

        # Iteration limit
        if iteration >= 10:
            return "finalize"

        return "continue"

    # Create the graph
    workflow = StateGraph(ToTState)

    # Add nodes
    workflow.add_node("generate", generate_thoughts)
    workflow.add_node("evaluate", evaluate_thoughts)
    workflow.add_node("finalize", select_best_path)

    # Add edges
    workflow.set_entry_point("generate")
    workflow.add_edge("generate", "evaluate")
    workflow.add_conditional_edges(
        "evaluate",
        should_continue,
        {
            "continue": "generate",
            "finalize": "finalize"
        }
    )
    workflow.add_edge("finalize", END)

    return workflow.compile()


# Example usage
if __name__ == "__main__":
    agent = create_tree_of_thought_agent(max_depth=3, breadth=3)

    initial_state = {
        "messages": [
            HumanMessage(content="How can we reduce plastic waste in urban areas?")
        ],
        "problem": "",
        "thought_tree": [],
        "current_thoughts": [],
        "best_path": [],
        "max_depth": 3,
        "breadth": 3,
        "iteration": 0
    }

    print("Tree of Thought Agent Example")
    print("=" * 50)

    result = agent.invoke(initial_state)

    print("\n🌳 Problem:")
    print(result["problem"])

    print("\n📝 Exploration Process:")
    for msg in result["messages"]:
        if isinstance(msg, AIMessage):
            print(f"\n{msg.content}")

    print("\n" + "=" * 50)
    print(f"🌲 Total thoughts explored: {len(result['thought_tree'])}")

    if result.get("best_path"):
        print(f"✅ Solution found with {len(result['best_path'])} steps")
