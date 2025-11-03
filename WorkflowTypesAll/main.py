"""
Main Demo Runner for All LangGraph Workflow Types

This script demonstrates all five workflow control patterns:
1. Sequential/Linear
2. Branching/Router
3. Event-Driven
4. Graph-Based
5. State-Machine/ConditionalEdge
"""

import sys
from sequential_workflow import run_sequential_workflow
from branching_workflow import run_branching_workflow
from event_driven_workflow import run_event_driven_workflow
from graph_based_workflow import run_graph_based_workflow
from state_machine_workflow import run_state_machine_workflow


def print_menu():
    """Display the main menu."""
    print("\n" + "="*70)
    print("🚀 LANGGRAPH WORKFLOW DEMONSTRATIONS")
    print("="*70)
    print("\nSelect a workflow type to run:\n")
    print("  1. Sequential/Linear Workflow")
    print("     └─ Simple linear flow where each node executes one after another")
    print("\n  2. Branching/Router Workflow")
    print("     └─ Conditional routing where flow branches based on state")
    print("\n  3. Event-Driven Workflow")
    print("     └─ Event-based architecture with parallel event processors")
    print("\n  4. Graph-Based Workflow")
    print("     └─ Complex graph with cycles and multiple interconnected paths")
    print("\n  5. State-Machine/ConditionalEdge Workflow")
    print("     └─ Finite state machine with complex state transitions")
    print("\n  6. Run ALL Workflows (Demo All)")
    print("\n  0. Exit")
    print("\n" + "="*70)


def run_all_demos():
    """Run all workflow demonstrations."""
    print("\n" + "🎬 "*20)
    print("RUNNING ALL WORKFLOW DEMONSTRATIONS")
    print("🎬 "*20 + "\n")

    input("Press Enter to start Sequential Workflow demo...")
    demo_sequential()

    input("\nPress Enter to start Branching Workflow demo...")
    demo_branching()

    input("\nPress Enter to start Event-Driven Workflow demo...")
    demo_event_driven()

    input("\nPress Enter to start Graph-Based Workflow demo...")
    demo_graph_based()

    input("\nPress Enter to start State-Machine Workflow demo...")
    demo_state_machine()

    print("\n" + "🎉 "*20)
    print("ALL DEMONSTRATIONS COMPLETE!")
    print("🎉 "*20 + "\n")


def demo_sequential():
    """Run Sequential Workflow demo."""
    print("\n" + "📖 "*20)
    print("DEMO: Sequential/Linear Workflow")
    print("📖 "*20)
    print("\nThis workflow processes text through a linear sequence of steps.")
    print("Each step transforms the data before passing to the next.\n")

    run_sequential_workflow("hello world from langgraph")


def demo_branching():
    """Run Branching Workflow demo."""
    print("\n" + "📖 "*20)
    print("DEMO: Branching/Router Workflow")
    print("📖 "*20)
    print("\nThis workflow routes to different processing paths based on input.")
    print("Testing with multiple inputs to show different branches:\n")

    test_numbers = [-15, 0, 5, 50]
    for num in test_numbers:
        run_branching_workflow(num)
        if num != test_numbers[-1]:
            input("Press Enter for next branch test...")


def demo_event_driven():
    """Run Event-Driven Workflow demo."""
    print("\n" + "📖 "*20)
    print("DEMO: Event-Driven Workflow")
    print("📖 "*20)
    print("\nThis workflow processes events through specialized handlers.")
    print("Different event types are routed to appropriate processors.\n")

    events = [
        {
            "type": "user_action",
            "priority": "high",
            "data": {"action": "login", "user_id": "user_123"}
        },
        {
            "type": "system_event",
            "priority": "low",
            "data": {"status": "healthy", "service": "api_gateway"}
        },
        {
            "type": "data_update",
            "priority": "medium",
            "data": {"entity": "customer_profile", "id": "cust_456"}
        },
        {
            "type": "user_action",
            "priority": "high",
            "data": {"action": "checkout", "user_id": "user_789"}
        }
    ]

    run_event_driven_workflow(events)


def demo_graph_based():
    """Run Graph-Based Workflow demo."""
    print("\n" + "📖 "*20)
    print("DEMO: Graph-Based Workflow")
    print("📖 "*20)
    print("\nThis workflow uses a complex graph structure with cycles.")
    print("Simulates a content moderation pipeline with review loops.\n")

    print("Test 1: High-quality content (direct approval)")
    run_graph_based_workflow(
        "This is a comprehensive article about artificial intelligence and machine learning applications",
        max_reviews=2
    )

    input("\nPress Enter for next test...")

    print("\nTest 2: Low-quality content (triggers review loop)")
    run_graph_based_workflow("Short", max_reviews=2)

    input("\nPress Enter for next test...")

    print("\nTest 3: Unsafe content (rejected)")
    run_graph_based_workflow("This is spam and malicious harmful content", max_reviews=2)


def demo_state_machine():
    """Run State-Machine Workflow demo."""
    print("\n" + "📖 "*20)
    print("DEMO: State-Machine/ConditionalEdge Workflow")
    print("📖 "*20)
    print("\nThis workflow implements a finite state machine for order processing.")
    print("Shows different state transitions based on conditions.\n")

    print("Test 1: Successful order")
    run_state_machine_workflow(
        order_id="ORD-001",
        items_count=3,
        total_amount=99.99,
        shipping_address="123 Main St, City, State",
        payment_verified=True,
        inventory_available=True
    )

    input("\nPress Enter for next test...")

    print("\nTest 2: Payment retry scenario")
    run_state_machine_workflow(
        order_id="ORD-002",
        items_count=2,
        total_amount=49.99,
        shipping_address="456 Oak Ave, City, State",
        payment_verified=False,
        inventory_available=True
    )

    input("\nPress Enter for next test...")

    print("\nTest 3: Failed order (out of stock)")
    run_state_machine_workflow(
        order_id="ORD-003",
        items_count=5,
        total_amount=199.99,
        shipping_address="789 Elm St, City, State",
        payment_verified=True,
        inventory_available=False
    )


def main():
    """Main application loop."""
    while True:
        print_menu()

        try:
            choice = input("Enter your choice (0-6): ").strip()

            if choice == "0":
                print("\n👋 Thank you for exploring LangGraph workflows!")
                print("="*70 + "\n")
                sys.exit(0)

            elif choice == "1":
                demo_sequential()

            elif choice == "2":
                demo_branching()

            elif choice == "3":
                demo_event_driven()

            elif choice == "4":
                demo_graph_based()

            elif choice == "5":
                demo_state_machine()

            elif choice == "6":
                run_all_demos()

            else:
                print("\n❌ Invalid choice. Please select 0-6.")

            input("\n\nPress Enter to return to main menu...")

        except KeyboardInterrupt:
            print("\n\n👋 Exiting... Thank you!")
            sys.exit(0)
        except Exception as e:
            print(f"\n❌ Error: {e}")
            input("\nPress Enter to continue...")


if __name__ == "__main__":
    print("\n" + "🎯 "*20)
    print("Welcome to LangGraph Workflow Demonstrations!")
    print("🎯 "*20)
    print("\nThis demo showcases five different workflow control patterns")
    print("implemented using LangGraph.\n")

    try:
        main()
    except KeyboardInterrupt:
        print("\n\n👋 Exiting... Thank you!")
        sys.exit(0)
