"""
FileChatMessageHistory - Stores chat history in JSON files
Persistent storage using local file system
"""

from langchain.memory import ConversationBufferMemory, FileChatMessageHistory
from langchain.chains import ConversationChain
from langchain_openai import ChatOpenAI
import os
import json
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

def demo_file_chat_message_history():
    """
    FileChatMessageHistory persists conversations to JSON files.
    Best for: Local persistence, development, small-scale applications
    Limitations: Not suitable for concurrent access, limited scalability
    """

    print("=" * 60)
    print("BASIC FILE CHAT MESSAGE HISTORY")
    print("=" * 60)

    # Create directory for chat histories
    chat_dir = Path("./chat_histories")
    chat_dir.mkdir(exist_ok=True)

    session_id = "user_alice_session_1"
    file_path = chat_dir / f"{session_id}.json"

    print(f"📁 Chat history file: {file_path}")

    # Create file-based message history
    message_history = FileChatMessageHistory(str(file_path))

    print(f"✓ File-based message history created")

    # Add messages
    from langchain.schema import HumanMessage, AIMessage

    message_history.add_user_message("Hello! I'm starting a new project.")
    message_history.add_ai_message("Great! What kind of project are you working on?")
    message_history.add_user_message("A web application using Python and FastAPI.")
    message_history.add_ai_message("FastAPI is an excellent choice for building modern web APIs!")

    print("\n✓ Messages added to history")

    # Read messages back
    print("\n" + "=" * 60)
    print("READING MESSAGES FROM FILE")
    print("=" * 60)

    messages = message_history.messages
    for i, msg in enumerate(messages, 1):
        msg_type = "User" if msg.type == "human" else "AI"
        print(f"{i}. {msg_type}: {msg.content}")

    # Show the actual file content
    print("\n" + "=" * 60)
    print("FILE CONTENT (JSON)")
    print("=" * 60)

    with open(file_path, 'r') as f:
        file_content = json.load(f)
        print(json.dumps(file_content, indent=2))

    print("\n" + "=" * 60)
    print("INTEGRATED WITH MEMORY AND CHAIN")
    print("=" * 60)

    llm = ChatOpenAI(temperature=0.7, model="gpt-3.5-turbo")

    # Create a new session with file-based history
    session_id_2 = "technical_discussion"
    file_path_2 = chat_dir / f"{session_id_2}.json"

    # Create memory with file-based chat history
    memory = ConversationBufferMemory(
        chat_memory=FileChatMessageHistory(str(file_path_2)),
        return_messages=True
    )

    conversation = ConversationChain(
        llm=llm,
        memory=memory,
        verbose=True
    )

    # Have a conversation that will be persisted
    prompts = [
        "I need help with Python decorators.",
        "Can you show me an example?",
        "How are they used in web frameworks?",
    ]

    for prompt in prompts:
        print(f"\n{'='*60}")
        response = conversation.predict(input=prompt)
        print(f"User: {prompt}")
        print(f"Bot: {response[:150]}...")

    print("\n✓ Conversation persisted to file")

    # Demonstrate session resume
    print("\n" + "=" * 60)
    print("RESUMING SESSION FROM FILE")
    print("=" * 60)

    # Create a new conversation instance with the same file
    resumed_memory = ConversationBufferMemory(
        chat_memory=FileChatMessageHistory(str(file_path_2)),
        return_messages=True
    )

    resumed_conversation = ConversationChain(
        llm=llm,
        memory=resumed_memory,
        verbose=False
    )

    # Continue the conversation
    print("\n🔄 Resuming previous conversation...")
    continuation = resumed_conversation.predict(
        input="Can you summarize what we discussed?"
    )
    print(f"\nUser: Can you summarize what we discussed?")
    print(f"Bot: {continuation}")

    print("\n✓ Successfully resumed from persisted history!")

    print("\n" + "=" * 60)
    print("MULTIPLE SESSIONS")
    print("=" * 60)

    # Create multiple user sessions
    sessions = [
        ("user_1", ["Hi, I'm learning Python", "Tell me about lists"]),
        ("user_2", ["Hello, I need help with JavaScript", "Explain async/await"]),
        ("user_3", ["Hi, I'm working on machine learning", "What is gradient descent?"]),
    ]

    for session_name, messages in sessions:
        session_file = chat_dir / f"{session_name}.json"
        session_history = FileChatMessageHistory(str(session_file))

        for msg in messages:
            session_history.add_user_message(msg)
            session_history.add_ai_message(f"Response to: {msg}")

        print(f"✓ Created session: {session_name}")

    # List all sessions
    print("\n📁 All saved sessions:")
    for session_file in chat_dir.glob("*.json"):
        print(f"  - {session_file.name}")

    print("\n" + "=" * 60)
    print("SESSION MANAGEMENT")
    print("=" * 60)

    def load_session(session_id: str) -> List[Dict]:
        """Load a session from file."""
        file_path = chat_dir / f"{session_id}.json"
        if file_path.exists():
            history = FileChatMessageHistory(str(file_path))
            return [{"type": msg.type, "content": msg.content} for msg in history.messages]
        return []

    def clear_session(session_id: str) -> None:
        """Clear a session's history."""
        file_path = chat_dir / f"{session_id}.json"
        if file_path.exists():
            history = FileChatMessageHistory(str(file_path))
            history.clear()
            print(f"✓ Cleared session: {session_id}")

    # Test session management
    print("\n🔍 Loading user_1 session:")
    user_1_history = load_session("user_1")
    for msg in user_1_history[:4]:  # Show first 4 messages
        print(f"  {msg['type']}: {msg['content']}")

    print("\n🗑️  Clearing user_3 session:")
    clear_session("user_3")

    print("\n" + "=" * 60)
    print("USE CASE: CHATBOT WITH PERSISTENCE")
    print("=" * 60)

    def create_chatbot_session(user_id: str):
        """Create a persistent chatbot session."""
        session_file = chat_dir / f"chatbot_{user_id}.json"

        memory = ConversationBufferMemory(
            chat_memory=FileChatMessageHistory(str(session_file)),
            return_messages=True
        )

        return ConversationChain(llm=llm, memory=memory, verbose=False)

    # Create chatbot for user
    print("\n🤖 Creating chatbot for user 'john_doe'...")
    chatbot = create_chatbot_session("john_doe")

    # First conversation
    print("\n--- First Conversation ---")
    resp1 = chatbot.predict(input="My name is John and I love Python programming.")
    print(f"User: My name is John and I love Python programming.")
    print(f"Bot: {resp1[:100]}...")

    # Simulate closing and reopening
    print("\n🔄 Simulating app restart...")
    chatbot = create_chatbot_session("john_doe")  # Recreate with same session

    # Continue conversation
    print("\n--- Continued Conversation (after restart) ---")
    resp2 = chatbot.predict(input="What's my name and what do I like?")
    print(f"User: What's my name and what do I like?")
    print(f"Bot: {resp2}")

    print("\n" + "=" * 60)
    print("FILE CHAT MESSAGE HISTORY BENEFITS")
    print("=" * 60)
    print("✓ Simple persistent storage")
    print("✓ Human-readable JSON format")
    print("✓ Easy to backup and restore")
    print("✓ No external dependencies")
    print("✓ Perfect for development and testing")
    print("✓ Individual files per session")

    print("\n" + "=" * 60)
    print("STORAGE STATISTICS")
    print("=" * 60)
    total_sessions = len(list(chat_dir.glob("*.json")))
    print(f"Total sessions: {total_sessions}")
    print(f"Storage location: {chat_dir.absolute()}")

if __name__ == "__main__":
    print("\n" + "📄 FileChatMessageHistory Demo 📄".center(60))
    print("=" * 60)
    demo_file_chat_message_history()
    print("\n✅ Demo completed successfully!")
