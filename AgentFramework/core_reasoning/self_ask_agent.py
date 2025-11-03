"""
Self-Ask Agent Implementation
Agent breaks down complex questions into simpler sub-questions.
"""

from typing import TypedDict, Annotated, Sequence, List
from langchain_openai import ChatOpenAI
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage, SystemMessage
from langchain_core.tools import tool
from langgraph.graph import StateGraph, END
import operator
import os
from dotenv import load_dotenv

load_dotenv()


@tool
def intermediate_answer(question: str) -> str:
    """Answer a simple, factual question. Use this for sub-questions."""
    # Simulated answers - in production, use real search/knowledge base
    answers = {
        "what is the capital of france": "Paris",
        "what year did world war 2 end": "1945",
        "who wrote hamlet": "William Shakespeare",
        "what is the speed of light": "299,792,458 meters per second"
    }

    q_lower = question.lower()
    for key, value in answers.items():
        if key in q_lower:
            return value

    return f"[Simulated answer for: {question}]"


class SelfAskState(TypedDict):
    messages: Annotated[Sequence[BaseMessage], operator.add]
    original_question: str
    sub_questions: List[str]
    intermediate_answers: List[str]
    iterations: int


def create_self_ask_agent():
    """Create a Self-Ask agent that decomposes complex questions."""

    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)

    def decompose_question(state: SelfAskState):
        """Break down the question into sub-questions."""
        messages = state["messages"]
        original_question = state.get("original_question", "")

        if not original_question:
            # Extract original question from first human message
            for msg in messages:
                if isinstance(msg, HumanMessage):
                    original_question = msg.content
                    break

        system_prompt = SystemMessage(content="""You are an expert at breaking down complex questions into simpler sub-questions.

When given a question:
1. Identify what sub-questions need to be answered first
2. Ask ONE follow-up question that helps answer the main question
3. Format: "Follow up: <your sub-question>"

If you have enough information, provide the final answer starting with "So the final answer is:"
""")

        prompt = messages[-1].content if messages else original_question
        response = llm.invoke([system_prompt, HumanMessage(content=prompt)])

        return {
            "messages": [response],
            "original_question": original_question,
            "iterations": state.get("iterations", 0) + 1
        }

    def answer_sub_question(state: SelfAskState):
        """Answer the sub-question using the tool."""
        messages = state["messages"]
        last_message = messages[-1].content

        if "Follow up:" in last_message:
            # Extract the sub-question
            sub_question = last_message.split("Follow up:")[-1].strip()

            # Get answer using the tool
            answer = intermediate_answer.invoke({"question": sub_question})

            # Store the sub-question and answer
            sub_questions = state.get("sub_questions", [])
            intermediate_answers = state.get("intermediate_answers", [])

            sub_questions.append(sub_question)
            intermediate_answers.append(answer)

            # Create context message
            context = f"Intermediate answer: {answer}"
            context_msg = AIMessage(content=context)

            return {
                "messages": [context_msg],
                "sub_questions": sub_questions,
                "intermediate_answers": intermediate_answers
            }

        return {"messages": []}

    def should_continue(state: SelfAskState):
        """Determine if we need more sub-questions."""
        messages = state["messages"]
        last_message = messages[-1].content if messages else ""

        # Check iteration limit
        if state.get("iterations", 0) >= 10:
            return "end"

        # If we have a final answer, end
        if "So the final answer is:" in last_message:
            return "end"

        # If there's a follow-up question, continue
        if "Follow up:" in last_message:
            return "continue"

        return "end"

    # Create the graph
    workflow = StateGraph(SelfAskState)

    # Add nodes
    workflow.add_node("decompose", decompose_question)
    workflow.add_node("answer", answer_sub_question)

    # Add edges
    workflow.set_entry_point("decompose")
    workflow.add_conditional_edges(
        "decompose",
        should_continue,
        {
            "continue": "answer",
            "end": END
        }
    )
    workflow.add_edge("answer", "decompose")

    return workflow.compile()


# Example usage
if __name__ == "__main__":
    agent = create_self_ask_agent()

    initial_state = {
        "messages": [
            HumanMessage(content="What is the capital of the country where the Eiffel Tower is located?")
        ],
        "original_question": "",
        "sub_questions": [],
        "intermediate_answers": [],
        "iterations": 0
    }

    print("Self-Ask Agent Example")
    print("=" * 50)

    result = agent.invoke(initial_state)

    print("\n📝 Original Question:")
    print(result["original_question"])

    print("\n🔍 Sub-Questions & Answers:")
    for i, (q, a) in enumerate(zip(result.get("sub_questions", []), result.get("intermediate_answers", [])), 1):
        print(f"\n{i}. Q: {q}")
        print(f"   A: {a}")

    print("\n💡 Final Response:")
    for msg in result["messages"]:
        if isinstance(msg, AIMessage) and "So the final answer is:" in msg.content:
            print(msg.content)
            break

    print(f"\n✅ Completed in {result['iterations']} iterations")
