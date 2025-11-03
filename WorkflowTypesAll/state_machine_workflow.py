"""
State-Machine / ConditionalEdge Workflow using LangGraph
This demonstrates a finite state machine with complex state transitions and conditions.
Simulates an order processing system with multiple states.
"""

from typing import TypedDict, Literal
from langgraph.graph import StateGraph, END


class OrderState(TypedDict):
    """State for order processing state machine."""
    order_id: str
    current_state: str
    items_count: int
    total_amount: float
    payment_verified: bool
    inventory_available: bool
    shipping_address: str
    retry_count: int
    max_retries: int
    error_message: str
    state_history: list[str]
    final_status: str


def order_received(state: OrderState) -> OrderState:
    """Initial state: Order received."""
    print("📍 STATE: Order Received")
    state["current_state"] = "ORDER_RECEIVED"
    state["state_history"].append("ORDER_RECEIVED")

    print(f"   Order ID: {state['order_id']}")
    print(f"   Items: {state['items_count']}, Amount: ${state['total_amount']:.2f}")

    return state


def validate_order(state: OrderState) -> OrderState:
    """Validate order details."""
    print("📍 STATE: Validating Order")
    state["current_state"] = "VALIDATING"
    state["state_history"].append("VALIDATING")

    # Validation logic
    is_valid = (
        state["items_count"] > 0 and
        state["total_amount"] > 0 and
        len(state["shipping_address"]) > 0
    )

    if is_valid:
        print("   ✓ Order validation passed")
    else:
        print("   ✗ Order validation failed")
        state["error_message"] = "Invalid order details"

    return state


def validation_router(state: OrderState) -> Literal["verify_payment", "order_failed"]:
    """Route based on validation result."""
    is_valid = (
        state["items_count"] > 0 and
        state["total_amount"] > 0 and
        len(state["shipping_address"]) > 0
    )

    if is_valid:
        print("🔀 Transition: VALIDATING → PAYMENT_VERIFICATION")
        return "verify_payment"
    else:
        print("🔀 Transition: VALIDATING → FAILED")
        return "order_failed"


def verify_payment(state: OrderState) -> OrderState:
    """Verify payment."""
    print("📍 STATE: Verifying Payment")
    state["current_state"] = "PAYMENT_VERIFICATION"
    state["state_history"].append("PAYMENT_VERIFICATION")

    # Simulate payment verification
    if state["payment_verified"]:
        print("   ✓ Payment verified successfully")
    else:
        print("   ⚠️  Payment verification pending")
        state["retry_count"] += 1

    return state


def payment_router(state: OrderState) -> Literal["check_inventory", "retry_payment", "order_failed"]:
    """Route based on payment verification."""
    if state["payment_verified"]:
        print("🔀 Transition: PAYMENT_VERIFICATION → INVENTORY_CHECK")
        return "check_inventory"
    elif state["retry_count"] < state["max_retries"]:
        print(f"🔀 Transition: PAYMENT_VERIFICATION → RETRY (Attempt {state['retry_count']}/{state['max_retries']})")
        return "retry_payment"
    else:
        print("🔀 Transition: PAYMENT_VERIFICATION → FAILED (Max retries exceeded)")
        state["error_message"] = "Payment verification failed after max retries"
        return "order_failed"


def retry_payment(state: OrderState) -> OrderState:
    """Retry payment verification."""
    print("📍 STATE: Retrying Payment")
    state["current_state"] = "RETRY_PAYMENT"
    state["state_history"].append("RETRY_PAYMENT")

    # Simulate retry logic - auto-succeed on second retry for demo
    if state["retry_count"] >= 2:
        state["payment_verified"] = True
        print("   ✓ Payment verified on retry")
    else:
        print(f"   ⏳ Retry {state['retry_count']} in progress...")

    return state


def retry_router(state: OrderState) -> Literal["verify_payment"]:
    """Always route back to payment verification after retry."""
    print("🔀 Transition: RETRY_PAYMENT → PAYMENT_VERIFICATION")
    return "verify_payment"


def check_inventory(state: OrderState) -> OrderState:
    """Check inventory availability."""
    print("📍 STATE: Checking Inventory")
    state["current_state"] = "INVENTORY_CHECK"
    state["state_history"].append("INVENTORY_CHECK")

    if state["inventory_available"]:
        print("   ✓ All items in stock")
    else:
        print("   ✗ Items out of stock")
        state["error_message"] = "Insufficient inventory"

    return state


def inventory_router(state: OrderState) -> Literal["prepare_shipment", "order_failed"]:
    """Route based on inventory availability."""
    if state["inventory_available"]:
        print("🔀 Transition: INVENTORY_CHECK → PREPARING_SHIPMENT")
        return "prepare_shipment"
    else:
        print("🔀 Transition: INVENTORY_CHECK → FAILED")
        return "order_failed"


def prepare_shipment(state: OrderState) -> OrderState:
    """Prepare order for shipment."""
    print("📍 STATE: Preparing Shipment")
    state["current_state"] = "PREPARING_SHIPMENT"
    state["state_history"].append("PREPARING_SHIPMENT")

    print(f"   📦 Packing {state['items_count']} items")
    print(f"   📍 Shipping to: {state['shipping_address']}")

    return state


def ship_order(state: OrderState) -> OrderState:
    """Ship the order."""
    print("📍 STATE: Shipped")
    state["current_state"] = "SHIPPED"
    state["state_history"].append("SHIPPED")
    state["final_status"] = "SUCCESS"

    print("   🚚 Order shipped successfully!")

    return state


def order_failed(state: OrderState) -> OrderState:
    """Final state: Order failed."""
    print("📍 STATE: Failed")
    state["current_state"] = "FAILED"
    state["state_history"].append("FAILED")
    state["final_status"] = "FAILED"

    print(f"   ❌ Order failed: {state['error_message']}")

    return state


def create_state_machine_workflow():
    """Create and return a state machine workflow."""
    workflow = StateGraph(OrderState)

    # Add all states (nodes)
    workflow.add_node("order_received", order_received)
    workflow.add_node("validate_order", validate_order)
    workflow.add_node("verify_payment", verify_payment)
    workflow.add_node("retry_payment", retry_payment)
    workflow.add_node("check_inventory", check_inventory)
    workflow.add_node("prepare_shipment", prepare_shipment)
    workflow.add_node("ship_order", ship_order)
    workflow.add_node("order_failed", order_failed)

    # Set entry point
    workflow.set_entry_point("order_received")

    # Define state transitions
    workflow.add_edge("order_received", "validate_order")

    workflow.add_conditional_edges(
        "validate_order",
        validation_router,
        {
            "verify_payment": "verify_payment",
            "order_failed": "order_failed"
        }
    )

    workflow.add_conditional_edges(
        "verify_payment",
        payment_router,
        {
            "check_inventory": "check_inventory",
            "retry_payment": "retry_payment",
            "order_failed": "order_failed"
        }
    )

    workflow.add_conditional_edges(
        "retry_payment",
        retry_router,
        {
            "verify_payment": "verify_payment"
        }
    )

    workflow.add_conditional_edges(
        "check_inventory",
        inventory_router,
        {
            "prepare_shipment": "prepare_shipment",
            "order_failed": "order_failed"
        }
    )

    workflow.add_edge("prepare_shipment", "ship_order")
    workflow.add_edge("ship_order", END)
    workflow.add_edge("order_failed", END)

    return workflow.compile()


def run_state_machine_workflow(
    order_id: str,
    items_count: int,
    total_amount: float,
    shipping_address: str,
    payment_verified: bool,
    inventory_available: bool,
    max_retries: int = 3
):
    """Run the state machine workflow with given order details."""
    print("\n" + "="*60)
    print("🔄 STATE-MACHINE / CONDITIONAL EDGE WORKFLOW")
    print("   (Order Processing System)")
    print("="*60)

    app = create_state_machine_workflow()

    initial_state = {
        "order_id": order_id,
        "current_state": "INITIAL",
        "items_count": items_count,
        "total_amount": total_amount,
        "payment_verified": payment_verified,
        "inventory_available": inventory_available,
        "shipping_address": shipping_address,
        "retry_count": 0,
        "max_retries": max_retries,
        "error_message": "",
        "state_history": [],
        "final_status": ""
    }

    result = app.invoke(initial_state)

    print("\n" + "-"*60)
    print(f"✅ State Machine Complete!")
    print(f"Final Status: {result['final_status']}")
    print(f"Final State: {result['current_state']}")

    if result["error_message"]:
        print(f"Error: {result['error_message']}")

    print("\n📊 State Transition History:")
    for i, state in enumerate(result["state_history"], 1):
        print(f"   {i}. {state}")

    print("="*60 + "\n")

    return result


if __name__ == "__main__":
    # Example usage - test different scenarios

    print("Scenario 1: Successful order (all conditions met)\n")
    run_state_machine_workflow(
        order_id="ORD-001",
        items_count=3,
        total_amount=99.99,
        shipping_address="123 Main St, City, State",
        payment_verified=True,
        inventory_available=True
    )

    print("\nScenario 2: Payment verification with retries\n")
    run_state_machine_workflow(
        order_id="ORD-002",
        items_count=2,
        total_amount=49.99,
        shipping_address="456 Oak Ave, City, State",
        payment_verified=False,  # Will retry and succeed
        inventory_available=True
    )

    print("\nScenario 3: Failed order (invalid details)\n")
    run_state_machine_workflow(
        order_id="ORD-003",
        items_count=0,  # Invalid
        total_amount=0,  # Invalid
        shipping_address="",  # Invalid
        payment_verified=True,
        inventory_available=True
    )

    print("\nScenario 4: Out of stock\n")
    run_state_machine_workflow(
        order_id="ORD-004",
        items_count=5,
        total_amount=199.99,
        shipping_address="789 Elm St, City, State",
        payment_verified=True,
        inventory_available=False  # Out of stock
    )
