"""
MemoryAugmentedGraph - Context-aware processing with memory
Demonstrates: Conversational memory, context retention, personalization
"""

from typing import TypedDict, Literal
from langgraph.graph import StateGraph, END
from datetime import datetime

# Define state with memory
class MemoryState(TypedDict):
    user_id: str
    message: str
    conversation_history: list[dict]
    user_profile: dict
    context: dict
    response: str
    memory_updated: bool

# Simulated persistent memory storage
PERSISTENT_MEMORY = {
    "user123": {
        "name": "Alice",
        "preferences": {"language": "English", "tone": "professional"},
        "context": {"last_topic": None, "project": "Website Redesign"},
        "history_summary": []
    }
}

# Node functions
def memory_retrieval_node(state: MemoryState) -> MemoryState:
    """Retrieve user memory and context"""
    print(f"\n🧠 MEMORY RETRIEVAL: Loading user context...")

    user_id = state["user_id"]

    # Retrieve user profile and history
    if user_id in PERSISTENT_MEMORY:
        user_profile = PERSISTENT_MEMORY[user_id]
        conversation_history = user_profile.get("history_summary", [])
        context = user_profile.get("context", {})

        print(f"   User: {user_profile.get('name', 'Unknown')}")
        print(f"   Previous interactions: {len(conversation_history)}")
        print(f"   Current context: {context}")
    else:
        user_profile = {"name": "Unknown", "preferences": {}}
        conversation_history = []
        context = {}
        print(f"   New user: {user_id}")

    return {
        **state,
        "user_profile": user_profile,
        "conversation_history": conversation_history,
        "context": context
    }

def context_analysis_node(state: MemoryState) -> MemoryState:
    """Analyze current message in context of history"""
    print(f"\n🔍 CONTEXT ANALYSIS: Analyzing message with context...")

    message = state["message"].lower()
    context = state.get("context", {})
    history = state.get("conversation_history", [])

    # Extract intent and entities
    intent = "general"
    entities = {}

    # Check for references to previous context
    if any(word in message for word in ["it", "that", "the same", "also"]):
        print(f"   Reference to previous context detected")
        if context.get("last_topic"):
            entities["referenced_topic"] = context["last_topic"]

    # Determine intent
    if "?" in message:
        intent = "question"
    elif any(word in message for word in ["update", "change", "modify"]):
        intent = "update_request"
    elif any(word in message for word in ["status", "progress", "how is"]):
        intent = "status_check"
    elif any(word in message for word in ["remember", "recall", "mentioned"]):
        intent = "memory_query"

    # Extract topic
    if "project" in message or context.get("project"):
        entities["project"] = context.get("project", "Unknown Project")

    print(f"   Intent: {intent}")
    print(f"   Entities: {entities}")

    # Update context with current topic
    new_context = {
        **context,
        "last_intent": intent,
        "last_entities": entities,
        "timestamp": datetime.now().isoformat()
    }

    return {
        **state,
        "context": new_context
    }

def response_generation_node(state: MemoryState) -> MemoryState:
    """Generate context-aware response"""
    print(f"\n💬 RESPONSE GENERATION: Creating personalized response...")

    message = state["message"]
    user_profile = state["user_profile"]
    context = state["context"]
    history = state.get("conversation_history", [])

    user_name = user_profile.get("name", "there")
    intent = context.get("last_intent", "general")

    # Generate response based on context
    if intent == "question":
        if context.get("last_entities", {}).get("referenced_topic"):
            topic = context["last_entities"]["referenced_topic"]
            response = f"Hi {user_name}, regarding {topic} that we discussed earlier: "
            response += "Based on our previous conversation, here's an update..."
        else:
            response = f"Hi {user_name}, let me help you with that question. "
            response += "I don't have previous context, but I can provide general information."

    elif intent == "status_check":
        project = context.get("project", "your project")
        if len(history) > 0:
            response = f"Hi {user_name}, checking on {project}. "
            response += f"Last time we talked about it on {history[-1].get('date', 'recently')}. "
            response += "Current status: On track, 75% complete."
        else:
            response = f"Hi {user_name}, I don't have previous status updates for {project}."

    elif intent == "memory_query":
        if len(history) > 0:
            last_interaction = history[-1]
            response = f"Yes {user_name}, I remember! "
            response += f"We discussed: {last_interaction.get('summary', 'various topics')}. "
        else:
            response = f"Hi {user_name}, this is our first interaction, so I don't have previous memories yet."

    elif intent == "update_request":
        response = f"Got it, {user_name}! I'll update that information. "
        response += "Your preferences have been saved for future interactions."

    else:
        # Check for personalization
        if user_profile.get("preferences", {}).get("tone") == "professional":
            response = f"Hello {user_name}, I appreciate you reaching out. "
        else:
            response = f"Hey {user_name}! "

        response += "How can I assist you today?"

    print(f"   Response: {response[:100]}...")

    return {
        **state,
        "response": response
    }

def memory_update_node(state: MemoryState) -> MemoryState:
    """Update memory with current interaction"""
    print(f"\n💾 MEMORY UPDATE: Storing interaction...")

    user_id = state["user_id"]
    message = state["message"]
    response = state["response"]
    context = state["context"]

    # Create interaction record
    interaction = {
        "date": datetime.now().strftime("%Y-%m-%d"),
        "message": message[:100],
        "intent": context.get("last_intent"),
        "summary": f"{context.get('last_intent', 'Interaction')} about {context.get('last_entities', {}).get('project', 'general topic')}"
    }

    # Update persistent memory (simulated)
    if user_id not in PERSISTENT_MEMORY:
        PERSISTENT_MEMORY[user_id] = {
            "name": state["user_profile"].get("name", "Unknown"),
            "preferences": {},
            "context": context,
            "history_summary": []
        }

    # Append to history (keep last 10)
    history = PERSISTENT_MEMORY[user_id].get("history_summary", [])
    history.append(interaction)
    PERSISTENT_MEMORY[user_id]["history_summary"] = history[-10:]

    # Update context
    PERSISTENT_MEMORY[user_id]["context"] = context

    print(f"   Stored interaction")
    print(f"   Total history items: {len(PERSISTENT_MEMORY[user_id]['history_summary'])}")

    return {
        **state,
        "memory_updated": True
    }

# Build the graph
def create_memory_augmented_graph() -> StateGraph:
    """Create memory-augmented graph"""
    workflow = StateGraph(MemoryState)

    # Add nodes
    workflow.add_node("memory_retrieval", memory_retrieval_node)
    workflow.add_node("context_analysis", context_analysis_node)
    workflow.add_node("response_generation", response_generation_node)
    workflow.add_node("memory_update", memory_update_node)

    # Set entry point
    workflow.set_entry_point("memory_retrieval")

    # Add edges
    workflow.add_edge("memory_retrieval", "context_analysis")
    workflow.add_edge("context_analysis", "response_generation")
    workflow.add_edge("response_generation", "memory_update")
    workflow.add_edge("memory_update", END)

    return workflow.compile()

# Example usage
if __name__ == "__main__":
    print("=" * 70)
    print("MemoryAugmentedGraph Example - Context-Aware Processing")
    print("=" * 70)

    app = create_memory_augmented_graph()

    # Simulate a conversation with memory
    conversation = [
        {"user_id": "user123", "message": "How is the Website Redesign project going?"},
        {"user_id": "user123", "message": "Can you give me more details about it?"},
        {"user_id": "user123", "message": "What did we discuss last time?"},
        {"user_id": "user456", "message": "Hello, I need some help"},  # New user
        {"user_id": "user123", "message": "I want to update the project timeline"},
    ]

    for i, turn in enumerate(conversation, 1):
        print(f"\n{'=' * 70}")
        print(f"Turn {i} - User: {turn['user_id']}")
        print(f"{'=' * 70}")
        print(f"Message: {turn['message']}")

        initial_state: MemoryState = {
            "user_id": turn["user_id"],
            "message": turn["message"],
            "conversation_history": [],
            "user_profile": {},
            "context": {},
            "response": "",
            "memory_updated": False
        }

        final_state = app.invoke(initial_state)

        print(f"\n🤖 Assistant Response:")
        print(f"   {final_state['response']}")

    # Show final memory state
    print(f"\n{'=' * 70}")
    print("Final Memory State:")
    print(f"{'=' * 70}")
    for user_id, data in PERSISTENT_MEMORY.items():
        print(f"\n👤 User: {user_id} ({data['name']})")
        print(f"   Interactions: {len(data['history_summary'])}")
        print(f"   Last topic: {data['context'].get('project', 'N/A')}")
