"""
Reflexion Agent Implementation
Agent learns from failures by maintaining episodic memory and self-reflecting.
"""

from typing import TypedDict, Annotated, Sequence, List, Dict
from langchain_openai import ChatOpenAI
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage, SystemMessage
from langgraph.graph import StateGraph, END
import operator
from dotenv import load_dotenv

load_dotenv()


class ReflexionState(TypedDict):
    messages: Annotated[Sequence[BaseMessage], operator.add]
    task: str
    attempts: List[Dict[str, str]]
    reflections: List[str]
    current_attempt: str
    iteration: int
    max_iterations: int
    success: bool


def create_reflexion_agent(max_iterations: int = 3):
    """Create a Reflexion agent that learns from previous attempts."""

    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.7)

    def attempt_task(state: ReflexionState):
        """Make an attempt at solving the task."""
        task = state.get("task", "")
        iteration = state.get("iteration", 0)
        reflections = state.get("reflections", [])
        previous_attempts = state.get("attempts", [])

        if not task:
            for msg in state["messages"]:
                if isinstance(msg, HumanMessage):
                    task = msg.content
                    break

        # Build context from previous attempts and reflections
        context = ""
        if previous_attempts:
            context = "\nPrevious attempts and outcomes:\n"
            for i, attempt in enumerate(previous_attempts):
                context += f"\nAttempt {i+1}:\n"
                context += f"  Action: {attempt.get('action', '')}\n"
                context += f"  Outcome: {attempt.get('outcome', '')}\n"

        if reflections:
            context += "\nInsights from reflection:\n"
            for i, reflection in enumerate(reflections):
                context += f"{i+1}. {reflection}\n"

        system_prompt = SystemMessage(content=f"""You are an agent using the Reflexion framework.

Learn from your previous attempts and reflections to improve your approach.

{context}

Task: {task}

Provide your attempt with:
1. Your reasoning based on past experiences
2. Your proposed action/solution
""")

        response = llm.invoke([system_prompt])

        return {
            "messages": [AIMessage(content=f"🎯 Attempt {iteration + 1}:\n{response.content}")],
            "task": task,
            "current_attempt": response.content,
            "iteration": iteration + 1
        }

    def evaluate_attempt(state: ReflexionState):
        """Evaluate the current attempt."""
        current_attempt = state.get("current_attempt", "")
        task = state.get("task", "")

        system_prompt = SystemMessage(content="""You are an evaluator assessing task completion.

Evaluate if the attempt successfully addresses the task.

Provide:
1. Success determination (true/false)
2. What went well
3. What could be improved
4. Specific outcome/result

Format:
SUCCESS: [true/false]
WHAT WENT WELL: [...]
IMPROVEMENTS NEEDED: [...]
OUTCOME: [...]
""")

        evaluation_prompt = f"""Task: {task}

Attempt:
{current_attempt}

Evaluate this attempt:"""

        evaluation = llm.invoke([system_prompt, HumanMessage(content=evaluation_prompt)])

        # Parse evaluation
        content = evaluation.content
        success = "SUCCESS: true" in content

        # Extract outcome
        outcome = "Evaluated"
        if "OUTCOME:" in content:
            outcome = content.split("OUTCOME:")[1].strip().split("\n")[0]

        # Store attempt
        attempts = state.get("attempts", [])
        attempts.append({
            "action": current_attempt,
            "outcome": outcome,
            "evaluation": content
        })

        return {
            "messages": [AIMessage(content=f"📊 Evaluation:\n{content}")],
            "attempts": attempts,
            "success": success
        }

    def reflect_on_experience(state: ReflexionState):
        """Reflect on the experience to extract learnings."""
        attempts = state.get("attempts", [])
        task = state.get("task", "")

        if not attempts:
            return {"messages": []}

        last_attempt = attempts[-1]

        system_prompt = SystemMessage(content="""You are performing self-reflection on a failed attempt.

Analyze what went wrong and extract key learnings that will help succeed in the next attempt.

Provide specific, actionable insights such as:
- What assumptions were incorrect
- What approaches should be tried instead
- What patterns or constraints were missed
- What strategies would be more effective

Be concise and focus on the most important insight.""")

        reflection_prompt = f"""Task: {task}

Attempt: {last_attempt.get('action', '')}
Outcome: {last_attempt.get('outcome', '')}
Evaluation: {last_attempt.get('evaluation', '')}

What is the key learning from this attempt?"""

        reflection = llm.invoke([system_prompt, HumanMessage(content=reflection_prompt)])

        reflections = state.get("reflections", [])
        reflections.append(reflection.content)

        return {
            "messages": [AIMessage(content=f"💡 Reflection:\n{reflection.content}")],
            "reflections": reflections
        }

    def should_continue(state: ReflexionState):
        """Determine if we should continue trying."""
        iteration = state.get("iteration", 0)
        max_iterations = state.get("max_iterations", 3)
        success = state.get("success", False)

        if success:
            return "end"

        if iteration >= max_iterations:
            return "end"

        return "continue"

    # Create the graph
    workflow = StateGraph(ReflexionState)

    # Add nodes
    workflow.add_node("attempt", attempt_task)
    workflow.add_node("evaluate", evaluate_attempt)
    workflow.add_node("reflect", reflect_on_experience)

    # Add edges
    workflow.set_entry_point("attempt")
    workflow.add_edge("attempt", "evaluate")
    workflow.add_conditional_edges(
        "evaluate",
        should_continue,
        {
            "continue": "reflect",
            "end": END
        }
    )
    workflow.add_edge("reflect", "attempt")

    return workflow.compile()


# Example usage
if __name__ == "__main__":
    agent = create_reflexion_agent(max_iterations=3)

    initial_state = {
        "messages": [
            HumanMessage(content="Solve this puzzle: I have 6 eggs. I broke 2, fried 2, and ate 2. How many eggs do I have left?")
        ],
        "task": "",
        "attempts": [],
        "reflections": [],
        "current_attempt": "",
        "iteration": 0,
        "max_iterations": 3,
        "success": False
    }

    print("Reflexion Agent Example")
    print("=" * 50)

    result = agent.invoke(initial_state)

    print("\n📋 Task:")
    print(result["task"])

    print("\n📝 Learning Process:")
    for msg in result["messages"]:
        if isinstance(msg, AIMessage):
            print(f"\n{msg.content}")

    print("\n" + "=" * 50)

    if result.get("success"):
        print("✅ Task completed successfully!")
    else:
        print("⚠️ Task not completed within iteration limit")

    print(f"\n📊 Total attempts: {len(result.get('attempts', []))}")
    print(f"💡 Reflections generated: {len(result.get('reflections', []))}")
