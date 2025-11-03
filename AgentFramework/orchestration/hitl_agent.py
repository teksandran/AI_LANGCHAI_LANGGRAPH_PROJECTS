"""
Human-in-the-Loop (HITL) Agent Implementation
Agent seeks human approval or input at critical decision points.
"""

from typing import TypedDict, Annotated, Sequence, List
from langchain_openai import ChatOpenAI
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage, SystemMessage
from langgraph.graph import StateGraph, END
import operator
from dotenv import load_dotenv

load_dotenv()


class HITLState(TypedDict):
    messages: Annotated[Sequence[BaseMessage], operator.add]
    task: str
    current_step: int
    plan: List[str]
    human_feedback: List[str]
    waiting_for_human: bool
    approved: bool


def create_hitl_agent():
    """Create a Human-in-the-Loop agent that requests human approval."""

    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.5)

    def create_plan(state: HITLState):
        """Create a plan for the task."""
        messages = state["messages"]
        task = state.get("task", "")

        if not task:
            for msg in messages:
                if isinstance(msg, HumanMessage):
                    task = msg.content
                    break

        system_prompt = SystemMessage(content="""You are creating a plan that will be reviewed by a human.

Break down the task into clear, specific steps.
Make each step actionable and verifiable.

Return a simple list format:
1. [Step 1]
2. [Step 2]
3. [Step 3]
""")

        response = llm.invoke([system_prompt, HumanMessage(content=f"Task: {task}")])

        # Parse plan
        plan_lines = response.content.strip().split("\n")
        plan = [line.strip() for line in plan_lines if line.strip() and any(c.isalnum() for c in line)]

        plan_msg = AIMessage(
            content=f"📋 Proposed Plan:\n{response.content}\n\n⏸️  Waiting for human approval..."
        )

        return {
            "messages": [plan_msg],
            "task": task,
            "plan": plan,
            "waiting_for_human": True
        }

    def get_human_approval(state: HITLState):
        """Simulate getting human approval (in production, this would be interactive)."""
        plan = state.get("plan", [])

        # In a real application, this would pause and wait for actual human input
        # For demonstration, we'll simulate approval

        print("\n" + "="*50)
        print("🙋 HUMAN INPUT REQUIRED")
        print("="*50)
        print("\nProposed plan:")
        for i, step in enumerate(plan, 1):
            print(f"{i}. {step}")

        print("\n[In production, system would wait for human input here]")
        print("[For demo, auto-approving with simulated feedback]\n")

        # Simulated human feedback
        simulated_feedback = "Plan looks good. Please proceed with execution."
        simulated_approved = True

        # In production, replace above with actual input:
        # feedback = input("\nYour feedback (or 'approve' to proceed): ")
        # simulated_approved = feedback.lower() in ['approve', 'approved', 'yes', 'proceed']
        # simulated_feedback = feedback

        human_feedback = state.get("human_feedback", [])
        human_feedback.append(simulated_feedback)

        feedback_msg = HumanMessage(content=f"👤 Human: {simulated_feedback}")

        return {
            "messages": [feedback_msg],
            "human_feedback": human_feedback,
            "waiting_for_human": False,
            "approved": simulated_approved
        }

    def execute_step(state: HITLState):
        """Execute the current step of the plan."""
        plan = state.get("plan", [])
        current_step = state.get("current_step", 0)

        if current_step >= len(plan):
            return {
                "messages": [AIMessage(content="✅ All steps completed!")],
                "current_step": current_step
            }

        step = plan[current_step]

        # Simulate step execution
        system_prompt = SystemMessage(content="""You are executing a step from the plan.
Provide a brief description of what you're doing and the outcome.""")

        response = llm.invoke([system_prompt, HumanMessage(content=f"Execute: {step}")])

        step_msg = AIMessage(
            content=f"▶️  Step {current_step + 1}/{len(plan)}: {step}\n{response.content}"
        )

        return {
            "messages": [step_msg],
            "current_step": current_step + 1
        }

    def request_verification(state: HITLState):
        """Request human verification after executing a step."""
        current_step = state.get("current_step", 0)
        plan = state.get("plan", [])

        if current_step >= len(plan):
            return {"messages": [], "waiting_for_human": False}

        verify_msg = AIMessage(
            content=f"⏸️  Step {current_step} completed. Waiting for human verification..."
        )

        return {
            "messages": [verify_msg],
            "waiting_for_human": True
        }

    def get_human_verification(state: HITLState):
        """Get human verification to continue."""
        current_step = state.get("current_step", 0)

        # Simulate human verification
        print("\n" + "="*50)
        print("🙋 VERIFICATION REQUIRED")
        print("="*50)
        print(f"\nStep {current_step} has been executed.")
        print("[In production, human would verify here]")
        print("[For demo, auto-verifying]\n")

        # Simulated verification
        simulated_feedback = "Verified. Continue to next step."

        # In production:
        # feedback = input("\nVerify (type 'continue', 'retry', or provide feedback): ")
        # simulated_feedback = feedback

        human_feedback = state.get("human_feedback", [])
        human_feedback.append(simulated_feedback)

        verify_msg = HumanMessage(content=f"👤 Human: {simulated_feedback}")

        return {
            "messages": [verify_msg],
            "human_feedback": human_feedback,
            "waiting_for_human": False
        }

    def check_approval(state: HITLState):
        """Check if human approved the plan."""
        approved = state.get("approved", False)

        if approved:
            return "execute"
        else:
            return "replan"

    def should_continue(state: HITLState):
        """Check if there are more steps to execute."""
        current_step = state.get("current_step", 0)
        plan = state.get("plan", [])

        if current_step >= len(plan):
            return "end"

        return "continue"

    # Create the graph
    workflow = StateGraph(HITLState)

    # Add nodes
    workflow.add_node("plan", create_plan)
    workflow.add_node("get_approval", get_human_approval)
    workflow.add_node("execute", execute_step)
    workflow.add_node("request_verify", request_verification)
    workflow.add_node("get_verify", get_human_verification)

    # Add edges
    workflow.set_entry_point("plan")
    workflow.add_edge("plan", "get_approval")

    workflow.add_conditional_edges(
        "get_approval",
        check_approval,
        {
            "execute": "execute",
            "replan": "plan"
        }
    )

    workflow.add_edge("execute", "request_verify")
    workflow.add_edge("request_verify", "get_verify")

    workflow.add_conditional_edges(
        "get_verify",
        should_continue,
        {
            "continue": "execute",
            "end": END
        }
    )

    return workflow.compile()


# Example usage
if __name__ == "__main__":
    agent = create_hitl_agent()

    initial_state = {
        "messages": [
            HumanMessage(content="Set up a new web server with security configurations")
        ],
        "task": "",
        "current_step": 0,
        "plan": [],
        "human_feedback": [],
        "waiting_for_human": False,
        "approved": False
    }

    print("Human-in-the-Loop (HITL) Agent Example")
    print("=" * 50)
    print("\nThis agent will pause for human approval at key points.")
    print("In this demo, approvals are simulated.\n")

    result = agent.invoke(initial_state)

    print("\n" + "="*50)
    print("EXECUTION SUMMARY")
    print("="*50)

    print(f"\n📋 Task: {result['task']}")
    print(f"\n✅ Steps Completed: {result['current_step']}/{len(result['plan'])}")
    print(f"\n💬 Human Interactions: {len(result['human_feedback'])}")

    print("\n📝 Full Conversation:")
    for msg in result["messages"]:
        if isinstance(msg, (HumanMessage, AIMessage)):
            print(f"\n{msg.content}")

    print("\n" + "="*50)
    print("Note: In production, this would pause for actual human input.")
    print("Implement interactive input/output for real HITL functionality.")
