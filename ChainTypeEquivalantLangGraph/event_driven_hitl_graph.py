"""
Event-Driven Graph and Human-in-the-Loop (HITL) Graph Implementation
Demonstrates event-driven patterns and human interaction workflows
"""

from typing import TypedDict, Annotated, Literal
from langgraph.graph import StateGraph, END
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage, SystemMessage
from langchain_openai import ChatOpenAI
import operator
from datetime import datetime


# Event-Driven Graph
class EventDrivenState(TypedDict):
    """State for event-driven graph"""
    messages: Annotated[list[BaseMessage], operator.add]
    events: list[dict]
    current_event: dict
    event_type: str
    handlers_executed: list[str]
    processing_complete: bool


def event_listener(state: EventDrivenState) -> EventDrivenState:
    """Listen for and capture events"""
    # Simulate event capture
    events = state.get("events", [])

    if not events:
        # Create sample events if none exist
        events = [
            {"type": "user_action", "data": "User clicked button", "timestamp": datetime.now().isoformat()},
            {"type": "system_alert", "data": "High CPU usage detected", "timestamp": datetime.now().isoformat()},
            {"type": "data_update", "data": "New data available", "timestamp": datetime.now().isoformat()}
        ]

    current_event = events[0] if events else {}
    event_type = current_event.get("type", "unknown")

    return {
        "messages": [AIMessage(content=f"Event captured: {event_type}")],
        "events": events[1:],  # Remove processed event
        "current_event": current_event,
        "event_type": event_type,
        "handlers_executed": [],
        "processing_complete": False
    }


def user_action_handler(state: EventDrivenState) -> EventDrivenState:
    """Handle user action events"""
    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)

    event_data = state.get("current_event", {}).get("data", "")

    messages = [
        SystemMessage(content="You handle user actions. Respond appropriately."),
        HumanMessage(content=f"User action: {event_data}")
    ]

    response = llm.invoke(messages)
    handlers = state.get("handlers_executed", [])
    handlers.append("user_action_handler")

    return {
        "messages": [AIMessage(content=f"[User Action Handler] {response.content}")],
        "events": state["events"],
        "current_event": state["current_event"],
        "event_type": state["event_type"],
        "handlers_executed": handlers,
        "processing_complete": True
    }


def system_alert_handler(state: EventDrivenState) -> EventDrivenState:
    """Handle system alert events"""
    event_data = state.get("current_event", {}).get("data", "")

    response = f"System alert processed: {event_data}. Monitoring initiated."
    handlers = state.get("handlers_executed", [])
    handlers.append("system_alert_handler")

    return {
        "messages": [AIMessage(content=f"[System Alert Handler] {response}")],
        "events": state["events"],
        "current_event": state["current_event"],
        "event_type": state["event_type"],
        "handlers_executed": handlers,
        "processing_complete": True
    }


def data_update_handler(state: EventDrivenState) -> EventDrivenState:
    """Handle data update events"""
    event_data = state.get("current_event", {}).get("data", "")

    response = f"Data update processed: {event_data}. Cache refreshed."
    handlers = state.get("handlers_executed", [])
    handlers.append("data_update_handler")

    return {
        "messages": [AIMessage(content=f"[Data Update Handler] {response}")],
        "events": state["events"],
        "current_event": state["current_event"],
        "event_type": state["event_type"],
        "handlers_executed": handlers,
        "processing_complete": True
    }


def route_by_event_type(state: EventDrivenState) -> Literal["user_action", "system_alert", "data_update", "end"]:
    """Route to appropriate event handler"""
    event_type = state.get("event_type", "unknown")

    if event_type == "user_action":
        return "user_action"
    elif event_type == "system_alert":
        return "system_alert"
    elif event_type == "data_update":
        return "data_update"
    else:
        return "end"


def should_process_more_events(state: EventDrivenState) -> Literal["listener", "end"]:
    """Check if there are more events to process"""
    events = state.get("events", [])

    if events:
        return "listener"
    return "end"


def create_event_driven_graph():
    """Create an event-driven graph"""

    workflow = StateGraph(EventDrivenState)

    # Add nodes
    workflow.add_node("listener", event_listener)
    workflow.add_node("user_action", user_action_handler)
    workflow.add_node("system_alert", system_alert_handler)
    workflow.add_node("data_update", data_update_handler)

    # Set entry point
    workflow.set_entry_point("listener")

    # Route from listener to appropriate handler
    workflow.add_conditional_edges(
        "listener",
        route_by_event_type,
        {
            "user_action": "user_action",
            "system_alert": "system_alert",
            "data_update": "data_update",
            "end": END
        }
    )

    # After handling, check for more events
    workflow.add_conditional_edges(
        "user_action",
        should_process_more_events,
        {
            "listener": "listener",
            "end": END
        }
    )

    workflow.add_conditional_edges(
        "system_alert",
        should_process_more_events,
        {
            "listener": "listener",
            "end": END
        }
    )

    workflow.add_conditional_edges(
        "data_update",
        should_process_more_events,
        {
            "listener": "listener",
            "end": END
        }
    )

    return workflow.compile()


# Human-in-the-Loop (HITL) Graph
class HITLState(TypedDict):
    """State for Human-in-the-Loop graph"""
    messages: Annotated[list[BaseMessage], operator.add]
    task: str
    ai_proposal: str
    human_feedback: str
    approval_required: bool
    approved: bool
    revision_count: int
    final_output: str


def ai_processor(state: HITLState) -> HITLState:
    """AI processes the task and generates proposal"""
    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.7)

    task = state.get("task", "")
    human_feedback = state.get("human_feedback", "")
    revision_count = state.get("revision_count", 0)

    if revision_count == 0:
        messages = [
            SystemMessage(content="Generate a proposal for the given task."),
            HumanMessage(content=f"Task: {task}")
        ]
    else:
        previous_proposal = state.get("ai_proposal", "")
        messages = [
            SystemMessage(content="Revise the proposal based on human feedback."),
            HumanMessage(content=f"Task: {task}\n\nPrevious proposal: {previous_proposal}\n\nFeedback: {human_feedback}")
        ]

    response = llm.invoke(messages)

    return {
        "messages": [AIMessage(content=f"[AI] Proposal {'generated' if revision_count == 0 else 'revised'}")],
        "task": task,
        "ai_proposal": response.content,
        "human_feedback": "",
        "approval_required": True,
        "approved": False,
        "revision_count": revision_count,
        "final_output": ""
    }


def human_review(state: HITLState) -> HITLState:
    """Simulate human review (in real implementation, this would wait for actual human input)"""
    ai_proposal = state.get("ai_proposal", "")
    revision_count = state.get("revision_count", 0)

    # Simulate human review
    print("\n" + "="*50)
    print("HUMAN REVIEW REQUIRED")
    print("="*50)
    print(f"\nTask: {state.get('task', '')}")
    print(f"\nAI Proposal:\n{ai_proposal}")
    print("\n" + "-"*50)

    # Simulate human decision (in real implementation, this would be actual human input)
    # For demonstration, approve on second revision or if proposal is good enough
    if revision_count >= 1 or len(ai_proposal) > 200:
        approved = True
        feedback = "Approved! Good work."
    else:
        approved = False
        feedback = "Please provide more detail and expand on the key points."

    print(f"Human Decision: {'APPROVED' if approved else 'NEEDS REVISION'}")
    print(f"Feedback: {feedback}")
    print("="*50 + "\n")

    return {
        "messages": [HumanMessage(content=f"[Human] {'Approved' if approved else 'Revision requested'}")],
        "task": state["task"],
        "ai_proposal": ai_proposal,
        "human_feedback": feedback,
        "approval_required": False,
        "approved": approved,
        "revision_count": state.get("revision_count", 0) + 1,
        "final_output": ai_proposal if approved else ""
    }


def finalize_hitl(state: HITLState) -> HITLState:
    """Finalize after human approval"""
    return {
        "messages": [AIMessage(content="[System] Task completed with human approval")],
        "task": state["task"],
        "ai_proposal": state["ai_proposal"],
        "human_feedback": state["human_feedback"],
        "approval_required": False,
        "approved": True,
        "revision_count": state["revision_count"],
        "final_output": state["ai_proposal"]
    }


def needs_revision(state: HITLState) -> Literal["ai_processor", "finalize"]:
    """Determine if revision is needed or can finalize"""
    approved = state.get("approved", False)

    if approved:
        return "finalize"
    else:
        return "ai_processor"


def create_hitl_graph():
    """Create a Human-in-the-Loop graph"""

    workflow = StateGraph(HITLState)

    # Add nodes
    workflow.add_node("ai_processor", ai_processor)
    workflow.add_node("human_review", human_review)
    workflow.add_node("finalize", finalize_hitl)

    # Set entry point
    workflow.set_entry_point("ai_processor")

    # Flow: AI -> Human -> Decision
    workflow.add_edge("ai_processor", "human_review")

    # Conditional: either revise or finalize
    workflow.add_conditional_edges(
        "human_review",
        needs_revision,
        {
            "ai_processor": "ai_processor",
            "finalize": "finalize"
        }
    )

    workflow.add_edge("finalize", END)

    return workflow.compile()


# Advanced HITL with Multiple Approval Points
class AdvancedHITLState(TypedDict):
    """Advanced HITL with multiple checkpoints"""
    messages: Annotated[list[BaseMessage], operator.add]
    task: str
    stage: str
    stage_outputs: dict
    approvals: dict
    current_checkpoint: str
    all_approved: bool
    final_output: str


def stage_1_processor(state: AdvancedHITLState) -> AdvancedHITLState:
    """First processing stage"""
    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.5)

    messages = [
        SystemMessage(content="Complete stage 1: Initial draft"),
        HumanMessage(content=f"Task: {state['task']}")
    ]

    response = llm.invoke(messages)
    stage_outputs = state.get("stage_outputs", {})
    stage_outputs["stage_1"] = response.content

    return {
        "messages": [AIMessage(content="[Stage 1] Initial draft created")],
        "task": state["task"],
        "stage": "stage_1",
        "stage_outputs": stage_outputs,
        "approvals": state.get("approvals", {}),
        "current_checkpoint": "checkpoint_1",
        "all_approved": False,
        "final_output": ""
    }


def checkpoint_1(state: AdvancedHITLState) -> AdvancedHITLState:
    """First human checkpoint"""
    print(f"\n[CHECKPOINT 1] Review Stage 1 Output")
    print(f"Output: {state['stage_outputs']['stage_1'][:150]}...")

    # Simulate approval
    approvals = state.get("approvals", {})
    approvals["checkpoint_1"] = True

    return {
        "messages": [HumanMessage(content="[Checkpoint 1] Approved")],
        "task": state["task"],
        "stage": state["stage"],
        "stage_outputs": state["stage_outputs"],
        "approvals": approvals,
        "current_checkpoint": "",
        "all_approved": False,
        "final_output": ""
    }


def stage_2_processor(state: AdvancedHITLState) -> AdvancedHITLState:
    """Second processing stage"""
    stage_1_output = state["stage_outputs"]["stage_1"]
    stage_outputs = state.get("stage_outputs", {})
    stage_outputs["stage_2"] = f"[Refined] {stage_1_output}"

    return {
        "messages": [AIMessage(content="[Stage 2] Refinement complete")],
        "task": state["task"],
        "stage": "stage_2",
        "stage_outputs": stage_outputs,
        "approvals": state["approvals"],
        "current_checkpoint": "checkpoint_2",
        "all_approved": False,
        "final_output": ""
    }


def checkpoint_2(state: AdvancedHITLState) -> AdvancedHITLState:
    """Second human checkpoint"""
    print(f"\n[CHECKPOINT 2] Review Stage 2 Output")

    approvals = state.get("approvals", {})
    approvals["checkpoint_2"] = True

    # Check if all approved
    all_approved = all(approvals.values())

    return {
        "messages": [HumanMessage(content="[Checkpoint 2] Approved")],
        "task": state["task"],
        "stage": state["stage"],
        "stage_outputs": state["stage_outputs"],
        "approvals": approvals,
        "current_checkpoint": "",
        "all_approved": all_approved,
        "final_output": state["stage_outputs"]["stage_2"] if all_approved else ""
    }


def route_checkpoints(state: AdvancedHITLState) -> Literal["checkpoint_1", "stage_2"]:
    """Route through checkpoints"""
    current = state.get("current_checkpoint", "")

    if current == "checkpoint_1":
        return "checkpoint_1"
    return "stage_2"


def route_after_stage_2(state: AdvancedHITLState) -> Literal["checkpoint_2", "end"]:
    """Route after stage 2"""
    current = state.get("current_checkpoint", "")

    if current == "checkpoint_2":
        return "checkpoint_2"
    return "end"


def create_advanced_hitl_graph():
    """Create advanced HITL with multiple checkpoints"""

    workflow = StateGraph(AdvancedHITLState)

    workflow.add_node("stage_1", stage_1_processor)
    workflow.add_node("checkpoint_1", checkpoint_1)
    workflow.add_node("stage_2", stage_2_processor)
    workflow.add_node("checkpoint_2", checkpoint_2)

    workflow.set_entry_point("stage_1")

    workflow.add_conditional_edges(
        "stage_1",
        route_checkpoints,
        {
            "checkpoint_1": "checkpoint_1",
            "stage_2": "stage_2"
        }
    )

    workflow.add_edge("checkpoint_1", "stage_2")

    workflow.add_conditional_edges(
        "stage_2",
        route_after_stage_2,
        {
            "checkpoint_2": "checkpoint_2",
            "end": END
        }
    )

    workflow.add_edge("checkpoint_2", END)

    return workflow.compile()


if __name__ == "__main__":
    print("Event-Driven and HITL Graph Examples\n")

    # Test event-driven graph
    print("1. Event-Driven Graph:")
    print("=" * 50)
    event_graph = create_event_driven_graph()

    event_state = {
        "messages": [],
        "events": [],
        "current_event": {},
        "event_type": "",
        "handlers_executed": [],
        "processing_complete": False
    }

    result = event_graph.invoke(event_state)
    print(f"Handlers executed: {result.get('handlers_executed', [])}")

    # Test HITL graph
    print("\n\n2. Human-in-the-Loop Graph:")
    print("=" * 50)
    hitl_graph = create_hitl_graph()

    hitl_state = {
        "messages": [],
        "task": "Write a technical specification for a new API endpoint",
        "ai_proposal": "",
        "human_feedback": "",
        "approval_required": False,
        "approved": False,
        "revision_count": 0,
        "final_output": ""
    }

    result = hitl_graph.invoke(hitl_state)
    print(f"\nRevisions: {result['revision_count']}")
    print(f"Approved: {result['approved']}")

    # Test advanced HITL
    print("\n\n3. Advanced HITL with Multiple Checkpoints:")
    print("=" * 50)
    advanced_hitl = create_advanced_hitl_graph()

    advanced_state = {
        "messages": [],
        "task": "Create a project proposal",
        "stage": "",
        "stage_outputs": {},
        "approvals": {},
        "current_checkpoint": "",
        "all_approved": False,
        "final_output": ""
    }

    result = advanced_hitl.invoke(advanced_state)
    print(f"\nApprovals: {result['approvals']}")
    print(f"All approved: {result['all_approved']}")
