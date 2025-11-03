"""
HumanInLoopGraph (HITL) - Human approval workflows
Demonstrates: Human checkpoints, approval gates, interactive workflows
"""

from typing import TypedDict, Literal
from langgraph.graph import StateGraph, END

# Define state
class HITLState(TypedDict):
    request: str
    request_type: str
    automated_review: dict
    human_required: bool
    human_decision: str | None
    human_feedback: str | None
    final_decision: str
    audit_trail: list[dict]

# Node functions
def intake_node(state: HITLState) -> HITLState:
    """Receive and categorize request"""
    print(f"\n📥 INTAKE: Processing request...")

    request = state["request"].lower()

    # Categorize request
    if "refund" in request and ("$" in request or "usd" in request):
        request_type = "financial"
    elif "delete" in request and "account" in request:
        request_type = "account_deletion"
    elif "access" in request or "permission" in request:
        request_type = "access_control"
    elif "data" in request and ("export" in request or "download" in request):
        request_type = "data_request"
    else:
        request_type = "general"

    print(f"   Request type: {request_type}")

    return {
        **state,
        "request_type": request_type,
        "audit_trail": [{
            "stage": "intake",
            "timestamp": "2024-01-15T10:00:00",
            "action": f"Categorized as {request_type}"
        }]
    }

def automated_review_node(state: HITLState) -> HITLState:
    """Perform automated review"""
    print(f"\n🤖 AUTOMATED REVIEW: Analyzing request...")

    request_type = state["request_type"]
    request = state["request"]

    # Simulate automated checks
    checks = {
        "policy_compliant": True,
        "risk_level": "low",
        "fraud_score": 0.05,
        "user_history": "good_standing"
    }

    # Determine if human review needed
    human_required = False
    reason = ""

    if request_type == "financial":
        # Extract amount (simplified)
        import re
        amounts = re.findall(r'\$?(\d+)', request)
        amount = int(amounts[0]) if amounts else 0

        if amount > 1000:
            human_required = True
            reason = "High-value financial transaction"
            checks["risk_level"] = "medium"
    elif request_type == "account_deletion":
        human_required = True
        reason = "Irreversible action requires approval"
    elif request_type == "access_control":
        if "admin" in request or "elevated" in request:
            human_required = True
            reason = "Elevated privileges require approval"

    automated_review = {
        **checks,
        "human_required": human_required,
        "reason": reason
    }

    print(f"   Risk level: {checks['risk_level']}")
    print(f"   Human review required: {human_required}")
    if reason:
        print(f"   Reason: {reason}")

    return {
        **state,
        "automated_review": automated_review,
        "human_required": human_required,
        "audit_trail": state["audit_trail"] + [{
            "stage": "automated_review",
            "timestamp": "2024-01-15T10:01:00",
            "checks": checks,
            "human_required": human_required
        }]
    }

def human_review_node(state: HITLState) -> HITLState:
    """Request human review"""
    print(f"\n👤 HUMAN REVIEW REQUIRED")
    print(f"   {'─' * 50}")
    print(f"   Request: {state['request']}")
    print(f"   Type: {state['request_type']}")
    print(f"   Risk: {state['automated_review']['risk_level']}")
    print(f"   Reason: {state['automated_review']['reason']}")
    print(f"   {'─' * 50}")

    # Simulate human review (in real system, this would pause for human input)
    print(f"\n   ⏳ Waiting for human reviewer...")
    print(f"   Options: [Approve] [Reject] [Request More Info]")

    # Simulate approval based on request type
    if state["request_type"] == "account_deletion":
        # Simulate approval after verification
        decision = "approved"
        feedback = "User identity verified. Account is inactive. Approved for deletion."
    elif state["automated_review"]["risk_level"] == "medium":
        # Simulate approval with conditions
        decision = "approved_with_conditions"
        feedback = "Approved. Additional verification sent to user email."
    else:
        decision = "approved"
        feedback = "Request appears legitimate. Approved."

    print(f"\n   ✅ Human decision: {decision}")
    print(f"   💬 Feedback: {feedback}")

    return {
        **state,
        "human_decision": decision,
        "human_feedback": feedback,
        "audit_trail": state["audit_trail"] + [{
            "stage": "human_review",
            "timestamp": "2024-01-15T10:05:00",
            "decision": decision,
            "feedback": feedback,
            "reviewer": "john.doe@company.com"
        }]
    }

def auto_approve_node(state: HITLState) -> HITLState:
    """Automatically approve low-risk requests"""
    print(f"\n✅ AUTO APPROVE: Request approved automatically")

    decision = "auto_approved"

    print(f"   No human intervention required")
    print(f"   Risk level: {state['automated_review']['risk_level']}")

    return {
        **state,
        "final_decision": decision,
        "audit_trail": state["audit_trail"] + [{
            "stage": "auto_approve",
            "timestamp": "2024-01-15T10:02:00",
            "decision": decision
        }]
    }

def finalize_node(state: HITLState) -> HITLState:
    """Finalize decision"""
    print(f"\n🏁 FINALIZE: Processing final decision...")

    final_decision = state.get("human_decision", state.get("final_decision", "pending"))

    print(f"   Final decision: {final_decision}")

    # Execute the decision
    if "approved" in final_decision:
        print(f"   ✓ Executing approved action...")
        print(f"   ✓ Notifying user...")
        print(f"   ✓ Updating records...")
    else:
        print(f"   ✗ Action not executed")

    return {
        **state,
        "final_decision": final_decision,
        "audit_trail": state["audit_trail"] + [{
            "stage": "finalize",
            "timestamp": "2024-01-15T10:06:00",
            "final_decision": final_decision
        }]
    }

# Routing functions
def route_after_review(state: HITLState) -> Literal["human_review", "auto_approve"]:
    """Route based on whether human review is needed"""
    if state["human_required"]:
        return "human_review"
    return "auto_approve"

# Build the graph
def create_hitl_graph() -> StateGraph:
    """Create Human-in-the-Loop graph"""
    workflow = StateGraph(HITLState)

    # Add nodes
    workflow.add_node("intake", intake_node)
    workflow.add_node("automated_review", automated_review_node)
    workflow.add_node("human_review", human_review_node)
    workflow.add_node("auto_approve", auto_approve_node)
    workflow.add_node("finalize", finalize_node)

    # Set entry point
    workflow.set_entry_point("intake")

    # Add edges
    workflow.add_edge("intake", "automated_review")

    # Conditional routing
    workflow.add_conditional_edges(
        "automated_review",
        route_after_review,
        {
            "human_review": "human_review",
            "auto_approve": "auto_approve"
        }
    )

    workflow.add_edge("human_review", "finalize")
    workflow.add_edge("auto_approve", "finalize")
    workflow.add_edge("finalize", END)

    return workflow.compile()

# Example usage
if __name__ == "__main__":
    print("=" * 70)
    print("HumanInLoopGraph Example - Human Approval Workflow")
    print("=" * 70)

    app = create_hitl_graph()

    # Test cases
    test_cases = [
        "I want to request a refund of $50 for order #12345",
        "Please delete my account permanently",
        "I need admin access to the production database",
        "Can I download my data history?",
        "Requesting a refund of $2500 for defective product"
    ]

    for i, request in enumerate(test_cases, 1):
        print(f"\n{'=' * 70}")
        print(f"Request {i}")
        print(f"{'=' * 70}")

        initial_state: HITLState = {
            "request": request,
            "request_type": "",
            "automated_review": {},
            "human_required": False,
            "human_decision": None,
            "human_feedback": None,
            "final_decision": "",
            "audit_trail": []
        }

        final_state = app.invoke(initial_state)

        print(f"\n📋 Audit Trail Summary:")
        print(f"   Total stages: {len(final_state['audit_trail'])}")
        print(f"   Human review: {'Yes' if final_state['human_required'] else 'No'}")
        print(f"   Final decision: {final_state['final_decision']}")
