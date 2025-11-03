"""
EventDrivenGraph - Event-based reactive systems
Demonstrates: Event handling, reactive workflows, asynchronous processing
"""

from typing import TypedDict, Literal
from langgraph.graph import StateGraph, END
from datetime import datetime

# Define state
class EventState(TypedDict):
    events: list[dict]
    processed_events: list[dict]
    current_event: dict | None
    alerts: list[str]
    metrics: dict
    system_status: str

# Node functions
def event_listener_node(state: EventState) -> EventState:
    """Listen for and queue events"""
    print(f"\n👂 EVENT LISTENER: Processing event queue...")

    events = state.get("events", [])

    if not events:
        print(f"   No more events to process")
        return {
            **state,
            "current_event": None,
            "system_status": "idle"
        }

    # Get next event
    current_event = events[0]
    remaining_events = events[1:]

    print(f"   Event received: {current_event['type']} (Priority: {current_event.get('priority', 'normal')})")

    return {
        **state,
        "events": remaining_events,
        "current_event": current_event,
        "system_status": "processing"
    }

def event_classifier_node(state: EventState) -> EventState:
    """Classify and enrich event"""
    print(f"\n🏷️  EVENT CLASSIFIER: Analyzing event...")

    event = state["current_event"]
    event_type = event["type"]

    # Classify priority and category
    if event_type in ["error", "failure", "crash"]:
        category = "critical"
        priority = "high"
    elif event_type in ["warning", "timeout", "retry"]:
        category = "warning"
        priority = "medium"
    elif event_type in ["user_action", "request", "click"]:
        category = "user_event"
        priority = "normal"
    else:
        category = "info"
        priority = "low"

    enriched_event = {
        **event,
        "category": category,
        "priority": priority,
        "processed_at": datetime.now().isoformat()
    }

    print(f"   Classified as: {category} (Priority: {priority})")

    return {
        **state,
        "current_event": enriched_event
    }

def critical_handler_node(state: EventState) -> EventState:
    """Handle critical events"""
    print(f"\n🚨 CRITICAL HANDLER: Immediate action required!")

    event = state["current_event"]
    alert = f"CRITICAL ALERT: {event['type']} - {event.get('message', 'No details')}"

    print(f"   {alert}")
    print(f"   Actions: Notify ops team, trigger failover, create incident ticket")

    return {
        **state,
        "alerts": state.get("alerts", []) + [alert],
        "processed_events": state.get("processed_events", []) + [event]
    }

def warning_handler_node(state: EventState) -> EventState:
    """Handle warning events"""
    print(f"\n⚠️  WARNING HANDLER: Investigating issue...")

    event = state["current_event"]

    print(f"   Warning: {event.get('message', 'Unknown warning')}")
    print(f"   Actions: Log warning, monitor for escalation")

    return {
        **state,
        "processed_events": state.get("processed_events", []) + [event]
    }

def user_event_handler_node(state: EventState) -> EventState:
    """Handle user events"""
    print(f"\n👤 USER EVENT HANDLER: Processing user action...")

    event = state["current_event"]

    print(f"   User action: {event.get('action', 'unknown')}")
    print(f"   Actions: Update analytics, track engagement")

    # Update metrics
    metrics = state.get("metrics", {})
    event_type = event.get("action", "unknown")
    metrics[event_type] = metrics.get(event_type, 0) + 1

    return {
        **state,
        "metrics": metrics,
        "processed_events": state.get("processed_events", []) + [event]
    }

def info_handler_node(state: EventState) -> EventState:
    """Handle informational events"""
    print(f"\n📝 INFO HANDLER: Logging event...")

    event = state["current_event"]

    print(f"   Info: {event.get('message', 'Informational event')}")
    print(f"   Actions: Log to database")

    return {
        **state,
        "processed_events": state.get("processed_events", []) + [event]
    }

def metrics_aggregator_node(state: EventState) -> EventState:
    """Aggregate metrics"""
    print(f"\n📊 METRICS AGGREGATOR: Updating system metrics...")

    processed = state.get("processed_events", [])
    metrics = state.get("metrics", {})

    # Calculate metrics
    total_events = len(processed)
    critical_events = sum(1 for e in processed if e.get("category") == "critical")
    warning_events = sum(1 for e in processed if e.get("category") == "warning")

    print(f"   Total processed: {total_events}")
    print(f"   Critical: {critical_events}")
    print(f"   Warnings: {warning_events}")

    return {
        **state,
        "metrics": {
            **metrics,
            "total_events": total_events,
            "critical_events": critical_events,
            "warning_events": warning_events
        }
    }

# Routing functions
def route_by_category(state: EventState) -> Literal["critical", "warning", "user_event", "info"]:
    """Route based on event category"""
    event = state["current_event"]
    category = event.get("category", "info")

    return category

def should_continue_processing(state: EventState) -> Literal["continue", "finalize"]:
    """Check if more events to process"""
    if state.get("events") and len(state["events"]) > 0:
        return "continue"
    return "finalize"

# Build the graph
def create_event_driven_graph() -> StateGraph:
    """Create event-driven reactive graph"""
    workflow = StateGraph(EventState)

    # Add nodes
    workflow.add_node("listener", event_listener_node)
    workflow.add_node("classifier", event_classifier_node)
    workflow.add_node("critical_handler", critical_handler_node)
    workflow.add_node("warning_handler", warning_handler_node)
    workflow.add_node("user_event_handler", user_event_handler_node)
    workflow.add_node("info_handler", info_handler_node)
    workflow.add_node("metrics", metrics_aggregator_node)

    # Set entry point
    workflow.set_entry_point("listener")

    # Conditional edge from listener
    workflow.add_conditional_edges(
        "listener",
        should_continue_processing,
        {
            "continue": "classifier",
            "finalize": "metrics"
        }
    )

    # Route to appropriate handler
    workflow.add_conditional_edges(
        "classifier",
        route_by_category,
        {
            "critical": "critical_handler",
            "warning": "warning_handler",
            "user_event": "user_event_handler",
            "info": "info_handler"
        }
    )

    # All handlers go back to listener for next event
    workflow.add_edge("critical_handler", "listener")
    workflow.add_edge("warning_handler", "listener")
    workflow.add_edge("user_event_handler", "listener")
    workflow.add_edge("info_handler", "listener")

    # Metrics to end
    workflow.add_edge("metrics", END)

    return workflow.compile()

# Example usage
if __name__ == "__main__":
    print("=" * 70)
    print("EventDrivenGraph Example - Event-Based Reactive System")
    print("=" * 70)

    app = create_event_driven_graph()

    # Simulate event stream
    events = [
        {"type": "user_action", "action": "login", "user_id": "user123"},
        {"type": "request", "action": "page_view", "page": "/dashboard"},
        {"type": "warning", "message": "High memory usage detected"},
        {"type": "user_action", "action": "click", "element": "submit_button"},
        {"type": "error", "message": "Database connection failed"},
        {"type": "info", "message": "Backup completed successfully"},
        {"type": "failure", "message": "Payment processing failed"},
        {"type": "user_action", "action": "logout", "user_id": "user123"},
    ]

    print(f"\n📨 Event Stream: {len(events)} events queued")
    print("=" * 70)

    initial_state: EventState = {
        "events": events,
        "processed_events": [],
        "current_event": None,
        "alerts": [],
        "metrics": {},
        "system_status": "starting"
    }

    final_state = app.invoke(initial_state)

    print("\n" + "=" * 70)
    print("📊 System Summary:")
    print("=" * 70)
    print(f"Total events processed: {final_state['metrics'].get('total_events', 0)}")
    print(f"Critical events: {final_state['metrics'].get('critical_events', 0)}")
    print(f"Warnings: {final_state['metrics'].get('warning_events', 0)}")
    print(f"\nAlerts generated: {len(final_state.get('alerts', []))}")
    for alert in final_state.get("alerts", []):
        print(f"  - {alert}")
    print(f"\nUser action metrics:")
    for action, count in final_state["metrics"].items():
        if action not in ["total_events", "critical_events", "warning_events"]:
            print(f"  - {action}: {count}")
