"""
Event-Driven Workflow using LangGraph
This demonstrates event-driven architecture where nodes respond to events in the state.
"""

from typing import TypedDict, List, Dict, Any
from langgraph.graph import StateGraph, END


class EventState(TypedDict):
    """State for event-driven workflow."""
    events: List[Dict[str, Any]]
    processed_events: List[str]
    event_log: List[str]
    alerts: List[str]
    result: str


def event_dispatcher(state: EventState) -> EventState:
    """Dispatches and logs incoming events."""
    print("📍 Event Dispatcher: Processing incoming events...")

    for event in state["events"]:
        event_type = event.get("type", "unknown")
        event_data = event.get("data", {})
        log_entry = f"[{event_type}] {event_data}"
        state["event_log"].append(log_entry)
        print(f"   📨 Event received: {log_entry}")

    return state


def event_filter(state: EventState) -> EventState:
    """Filters events based on priority."""
    print("📍 Event Filter: Filtering high-priority events...")

    high_priority_events = [
        event for event in state["events"]
        if event.get("priority", "low") == "high"
    ]

    if high_priority_events:
        print(f"   ⚡ Found {len(high_priority_events)} high-priority events")
        for event in high_priority_events:
            state["alerts"].append(f"HIGH PRIORITY: {event['type']}")
    else:
        print("   ✓ No high-priority events")

    return state


def process_user_events(state: EventState) -> EventState:
    """Process user-related events."""
    print("📍 User Event Processor: Handling user events...")

    user_events = [e for e in state["events"] if e.get("type") == "user_action"]

    for event in user_events:
        action = event.get("data", {}).get("action", "unknown")
        result = f"User performed: {action}"
        state["processed_events"].append(result)
        print(f"   👤 {result}")

    if not user_events:
        print("   ℹ️  No user events to process")

    return state


def process_system_events(state: EventState) -> EventState:
    """Process system-related events."""
    print("📍 System Event Processor: Handling system events...")

    system_events = [e for e in state["events"] if e.get("type") == "system_event"]

    for event in system_events:
        status = event.get("data", {}).get("status", "unknown")
        result = f"System status: {status}"
        state["processed_events"].append(result)
        print(f"   🖥️  {result}")

    if not system_events:
        print("   ℹ️  No system events to process")

    return state


def process_data_events(state: EventState) -> EventState:
    """Process data-related events."""
    print("📍 Data Event Processor: Handling data events...")

    data_events = [e for e in state["events"] if e.get("type") == "data_update"]

    for event in data_events:
        entity = event.get("data", {}).get("entity", "unknown")
        result = f"Data updated: {entity}"
        state["processed_events"].append(result)
        print(f"   💾 {result}")

    if not data_events:
        print("   ℹ️  No data events to process")

    return state


def aggregate_results(state: EventState) -> EventState:
    """Aggregate all processed events."""
    print("📍 Aggregator: Compiling results...")

    total_events = len(state["events"])
    processed_count = len(state["processed_events"])
    alert_count = len(state["alerts"])

    state["result"] = (
        f"Processed {processed_count}/{total_events} events. "
        f"Generated {alert_count} alerts."
    )

    print(f"   📊 {state['result']}")
    return state


def create_event_driven_workflow():
    """Create and return an event-driven workflow graph."""
    workflow = StateGraph(EventState)

    # Add nodes
    workflow.add_node("dispatcher", event_dispatcher)
    workflow.add_node("filter", event_filter)
    workflow.add_node("process_user", process_user_events)
    workflow.add_node("process_system", process_system_events)
    workflow.add_node("process_data", process_data_events)
    workflow.add_node("aggregate", aggregate_results)

    # Set entry point
    workflow.set_entry_point("dispatcher")

    # Event processing flow
    workflow.add_edge("dispatcher", "filter")

    # Parallel processing of different event types
    workflow.add_edge("filter", "process_user")
    workflow.add_edge("filter", "process_system")
    workflow.add_edge("filter", "process_data")

    # All processors converge to aggregator
    workflow.add_edge("process_user", "aggregate")
    workflow.add_edge("process_system", "aggregate")
    workflow.add_edge("process_data", "aggregate")

    workflow.add_edge("aggregate", END)

    return workflow.compile()


def run_event_driven_workflow(events: List[Dict[str, Any]]):
    """Run the event-driven workflow with given events."""
    print("\n" + "="*60)
    print("📨 EVENT-DRIVEN WORKFLOW")
    print("="*60)
    print(f"Processing {len(events)} events...\n")

    app = create_event_driven_workflow()

    initial_state = {
        "events": events,
        "processed_events": [],
        "event_log": [],
        "alerts": [],
        "result": ""
    }

    result = app.invoke(initial_state)

    print("\n" + "-"*60)
    print(f"✅ Workflow Complete!")
    print(f"Result: {result['result']}")

    if result["alerts"]:
        print("\n🚨 ALERTS:")
        for alert in result["alerts"]:
            print(f"   - {alert}")

    print("\n📝 Event Log:")
    for log in result["event_log"]:
        print(f"   - {log}")

    print("="*60 + "\n")

    return result


if __name__ == "__main__":
    # Example usage
    sample_events = [
        {
            "type": "user_action",
            "priority": "high",
            "data": {"action": "login", "user_id": "123"}
        },
        {
            "type": "system_event",
            "priority": "low",
            "data": {"status": "healthy", "service": "api"}
        },
        {
            "type": "data_update",
            "priority": "medium",
            "data": {"entity": "user_profile", "id": "123"}
        },
        {
            "type": "user_action",
            "priority": "high",
            "data": {"action": "purchase", "user_id": "456"}
        },
        {
            "type": "system_event",
            "priority": "high",
            "data": {"status": "warning", "service": "database"}
        }
    ]

    run_event_driven_workflow(sample_events)
