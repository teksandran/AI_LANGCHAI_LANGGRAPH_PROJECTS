"""
Critic Agent Implementation
Separate critic evaluates the generator's output and provides feedback.
"""

from typing import TypedDict, Annotated, Sequence, Dict
from langchain_openai import ChatOpenAI
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage, SystemMessage
from langgraph.graph import StateGraph, END
import operator
from dotenv import load_dotenv

load_dotenv()


class CriticState(TypedDict):
    messages: Annotated[Sequence[BaseMessage], operator.add]
    task: str
    generated_output: str
    critique: Dict[str, any]
    iteration: int
    max_iterations: int
    is_approved: bool


def create_critic_agent(max_iterations: int = 3):
    """Create a Critic agent with separate generator and critic roles."""

    generator_llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.7)
    critic_llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.3)

    def generator_node(state: CriticState):
        """Generate or revise content."""
        task = state.get("task", "")
        iteration = state.get("iteration", 0)
        critique = state.get("critique", {})

        if not task:
            for msg in state["messages"]:
                if isinstance(msg, HumanMessage):
                    task = msg.content
                    break

        if iteration == 0:
            # Initial generation
            system_prompt = SystemMessage(content="""You are a content generator.
Create high-quality content that addresses the user's request.""")

            response = generator_llm.invoke([system_prompt, HumanMessage(content=task)])
        else:
            # Revise based on critique
            previous_output = state.get("generated_output", "")
            critique_feedback = critique.get("feedback", "")

            system_prompt = SystemMessage(content="""You are revising your content based on critique.

Previous version:
{previous}

Critique:
{critique}

Create an improved version that addresses all the feedback points.""")

            prompt = system_prompt.content.format(
                previous=previous_output,
                critique=critique_feedback
            )

            response = generator_llm.invoke([SystemMessage(content=prompt)])

        return {
            "messages": [AIMessage(content=f"📝 Generated (v{iteration + 1}):\n{response.content}")],
            "task": task,
            "generated_output": response.content,
            "iteration": iteration + 1
        }

    def critic_node(state: CriticState):
        """Evaluate the generated content."""
        generated_output = state.get("generated_output", "")
        task = state.get("task", "")

        system_prompt = SystemMessage(content="""You are an expert critic evaluating content quality.

Evaluate the content on these criteria:
1. Relevance: Does it address the task? (Score: 0-10)
2. Clarity: Is it clear and well-organized? (Score: 0-10)
3. Completeness: Is it thorough? (Score: 0-10)
4. Quality: Overall quality? (Score: 0-10)

Provide:
- Scores for each criterion
- Specific feedback for improvement
- Overall approval (true/false) - approve if average score >= 8.0

Format your response as:
SCORES:
- Relevance: X/10
- Clarity: X/10
- Completeness: X/10
- Quality: X/10

FEEDBACK:
[Your detailed feedback]

APPROVED: [true/false]
""")

        critique_prompt = f"""Task: {task}

Content to evaluate:
{generated_output}

Provide your evaluation:"""

        critique_response = critic_llm.invoke([system_prompt, HumanMessage(content=critique_prompt)])

        # Parse critique
        content = critique_response.content
        approved = "APPROVED: true" in content

        # Extract scores (simple parsing)
        scores = {}
        lines = content.split("\n")
        for line in lines:
            if "Relevance:" in line:
                try:
                    scores["relevance"] = int(line.split(":")[1].strip().split("/")[0])
                except:
                    scores["relevance"] = 5
            elif "Clarity:" in line:
                try:
                    scores["clarity"] = int(line.split(":")[1].strip().split("/")[0])
                except:
                    scores["clarity"] = 5
            elif "Completeness:" in line:
                try:
                    scores["completeness"] = int(line.split(":")[1].strip().split("/")[0])
                except:
                    scores["completeness"] = 5
            elif "Quality:" in line:
                try:
                    scores["quality"] = int(line.split(":")[1].strip().split("/")[0])
                except:
                    scores["quality"] = 5

        critique = {
            "feedback": content,
            "scores": scores,
            "approved": approved
        }

        return {
            "messages": [AIMessage(content=f"⚖️ Critique:\n{content}")],
            "critique": critique,
            "is_approved": approved
        }

    def should_continue(state: CriticState):
        """Determine if we should continue iterating."""
        iteration = state.get("iteration", 0)
        max_iterations = state.get("max_iterations", 3)
        is_approved = state.get("is_approved", False)

        if is_approved:
            return "end"

        if iteration >= max_iterations:
            return "end"

        return "continue"

    # Create the graph
    workflow = StateGraph(CriticState)

    # Add nodes
    workflow.add_node("generator", generator_node)
    workflow.add_node("critic", critic_node)

    # Add edges
    workflow.set_entry_point("generator")
    workflow.add_edge("generator", "critic")
    workflow.add_conditional_edges(
        "critic",
        should_continue,
        {
            "continue": "generator",
            "end": END
        }
    )

    return workflow.compile()


# Example usage
if __name__ == "__main__":
    agent = create_critic_agent(max_iterations=3)

    initial_state = {
        "messages": [
            HumanMessage(content="Write a brief introduction to machine learning for beginners")
        ],
        "task": "",
        "generated_output": "",
        "critique": {},
        "iteration": 0,
        "max_iterations": 3,
        "is_approved": False
    }

    print("Critic Agent Example")
    print("=" * 50)

    result = agent.invoke(initial_state)

    print("\n📋 Task:")
    print(result["task"])

    print("\n📝 Generation & Critique Process:")
    for msg in result["messages"]:
        if isinstance(msg, AIMessage):
            print(f"\n{msg.content}")

    print("\n" + "=" * 50)

    if result.get("is_approved"):
        print("✅ Content approved by critic!")
    else:
        print("⚠️ Max iterations reached")

    if result.get("critique"):
        scores = result["critique"].get("scores", {})
        if scores:
            avg_score = sum(scores.values()) / len(scores)
            print(f"📊 Final average score: {avg_score:.1f}/10")
