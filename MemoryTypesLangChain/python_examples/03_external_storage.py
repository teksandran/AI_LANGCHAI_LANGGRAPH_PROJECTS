"""
External Storage Memory Types in LangChain (Python)

This file demonstrates memory with external persistence:
1. RedisChatMessageHistory
2. SQLChatMessageHistory
3. FileChatMessageHistory
4. MongoDBChatMessageHistory
5. ZepMemory
"""

import os
import json
from pathlib import Path
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain.chains import ConversationChain
from langchain.memory import ConversationBufferMemory
from langchain.schema import HumanMessage, AIMessage

# Load environment variables
load_dotenv()

llm = ChatOpenAI(
    temperature=0.7,
    model_name="gpt-3.5-turbo",
    openai_api_key=os.getenv("OPENAI_API_KEY")
)


def demonstrate_redis_memory():
    """
    1. RedisChatMessageHistory
    Stores chat history in Redis for distributed applications
    Best for: Scalable applications with multiple instances
    """
    print("\n" + "=" * 50)
    print("1. RedisChatMessageHistory")
    print("=" * 50)
    print("Description: Persists chat history in Redis\n")

    redis_url = os.getenv("REDIS_URL", "redis://localhost:6379")
    print(f"Redis Configuration: {redis_url}")
    print("\n⚠️  Requires Redis server running")
    print("Start Redis: docker run -d -p 6379:6379 redis:latest\n")

    example_code = """
# With Redis running:
from langchain_community.chat_message_histories import RedisChatMessageHistory
from langchain.memory import ConversationBufferMemory

message_history = RedisChatMessageHistory(
    session_id="user-123",
    url="redis://localhost:6379"
)

memory = ConversationBufferMemory(
    chat_memory=message_history,
    return_messages=True
)

# Save messages
memory.save_context(
    {"input": "Hello!"},
    {"output": "Hi there!"}
)

# Messages are now persisted in Redis
# Can be retrieved even after application restart
"""

    print("Example Code:")
    print(example_code)
    print("Use case: Multi-server deployments, session persistence")
    print("Benefits: High performance, automatic expiration, pub/sub support")

    # Try to actually connect if Redis is available
    try:
        from langchain_community.chat_message_histories import RedisChatMessageHistory

        message_history = RedisChatMessageHistory(
            session_id="demo-session",
            url=redis_url
        )

        memory = ConversationBufferMemory(
            chat_memory=message_history,
            return_messages=True
        )

        # Test save
        memory.save_context(
            {"input": "Testing Redis memory"},
            {"output": "Redis is working!"}
        )

        print("\n✅ Successfully connected to Redis and saved message!")

        # Retrieve
        messages = memory.load_memory_variables({})
        print(f"Retrieved {len(messages['history'])} messages from Redis")

    except Exception as e:
        print(f"\n⚠️  Redis not available: {e}")
        print("Install Redis to use this memory type")


def demonstrate_sql_memory():
    """
    2. SQLChatMessageHistory
    Stores chat history in SQL databases (SQLite, PostgreSQL, MySQL)
    Best for: Applications with existing SQL infrastructure
    """
    print("\n\n" + "=" * 50)
    print("2. SQLChatMessageHistory")
    print("=" * 50)
    print("Description: Persists chat history in SQL databases\n")

    try:
        from langchain_community.chat_message_histories import SQLChatMessageHistory
        from sqlalchemy import create_engine

        # Use SQLite for this example (file-based, no server needed)
        db_path = "chat_history.db"
        connection_string = f"sqlite:///{db_path}"

        print(f"✅ Creating SQLite database: {db_path}")

        # Create message history
        message_history = SQLChatMessageHistory(
            session_id="session-456",
            connection_string=connection_string,
            table_name="message_store"
        )

        memory = ConversationBufferMemory(
            chat_memory=message_history,
            return_messages=True
        )

        chain = ConversationChain(llm=llm, memory=memory, verbose=False)

        # Save some messages
        print("\nSaving messages to SQLite database...")
        response1 = chain.predict(input="What is SQL?")
        print(f"User: What is SQL?")
        print(f"AI: {response1}")

        response2 = chain.predict(input="Give me an example")
        print(f"\nUser: Give me an example")
        print(f"AI: {response2}")

        print("\n✅ Saved messages to SQLite database")

        # Show message count
        messages = memory.load_memory_variables({})
        print(f"\nRetrieved {len(messages['history'])} messages from database")

        # Show first few messages
        print("\n--- Database Contents (first 4 messages) ---")
        for i, msg in enumerate(messages['history'][:4], 1):
            msg_type = msg.__class__.__name__
            print(f"{i}. [{msg_type}]: {msg.content[:100]}...")

    except Exception as e:
        print(f"Error: {e}")
        print("Make sure SQLAlchemy is installed: pip install sqlalchemy")


def demonstrate_file_memory():
    """
    3. FileChatMessageHistory
    Stores chat history in local JSON files
    Best for: Development, testing, or single-user applications
    """
    print("\n\n" + "=" * 50)
    print("3. FileChatMessageHistory")
    print("=" * 50)
    print("Description: Persists chat history in JSON files\n")

    try:
        from langchain_community.chat_message_histories import FileChatMessageHistory

        # Create directory if it doesn't exist
        chat_dir = Path("chat_histories")
        chat_dir.mkdir(exist_ok=True)

        # Create file-based message history
        file_path = chat_dir / "user-789.json"
        message_history = FileChatMessageHistory(str(file_path))

        memory = ConversationBufferMemory(
            chat_memory=message_history,
            return_messages=True
        )

        chain = ConversationChain(llm=llm, memory=memory, verbose=False)

        # Have a conversation
        print("Starting conversation (saved to file)...\n")

        response1 = chain.predict(input="My name is Bob and I love JavaScript.")
        print("User: My name is Bob and I love JavaScript.")
        print(f"AI: {response1}")

        response2 = chain.predict(input="What is my name?")
        print("\nUser: What is my name?")
        print(f"AI: {response2}")

        # Show file contents
        print(f"\n--- File Contents ({file_path.name}) ---")
        if file_path.exists():
            with open(file_path, 'r') as f:
                content = json.load(f)
                print(json.dumps(content, indent=2))

        print(f"\n✅ Chat history saved to: {file_path}")

    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()


def demonstrate_mongodb_memory():
    """
    4. MongoDBChatMessageHistory
    Stores chat history in MongoDB
    Best for: Applications using MongoDB as primary database
    """
    print("\n\n" + "=" * 50)
    print("4. MongoDBChatMessageHistory")
    print("=" * 50)
    print("Description: Persists chat history in MongoDB\n")

    mongodb_uri = os.getenv("MONGODB_URI", "mongodb://localhost:27017")
    mongodb_db = os.getenv("MONGODB_DATABASE", "langchain_memory")

    print(f"MongoDB Configuration:")
    print(f"  URI: {mongodb_uri}")
    print(f"  Database: {mongodb_db}")
    print("\n⚠️  Requires MongoDB server running")
    print("Start MongoDB: docker run -d -p 27017:27017 mongo:latest\n")

    example_code = """
# With MongoDB running:
from langchain_community.chat_message_histories import MongoDBChatMessageHistory
from langchain.memory import ConversationBufferMemory

message_history = MongoDBChatMessageHistory(
    connection_string="mongodb://localhost:27017",
    session_id="user-session-123",
    database_name="langchain",
    collection_name="chat_history"
)

memory = ConversationBufferMemory(
    chat_memory=message_history,
    return_messages=True
)

# Save context
memory.save_context(
    {"input": "Hello MongoDB!"},
    {"output": "Hi! Your messages are saved to MongoDB."}
)

# Query with MongoDB's powerful aggregation
# from pymongo import MongoClient
# client = MongoClient("mongodb://localhost:27017")
# db = client["langchain"]
# sessions = db.chat_history.aggregate([
#     {"$group": {"_id": "$SessionId", "count": {"$sum": 1}}}
# ])
"""

    print("Example Code:")
    print(example_code)
    print("\nUse case: Document-based storage, flexible schema")
    print("Benefits: Scalable, rich queries, geographically distributed")

    # Try to actually connect if MongoDB is available
    try:
        from langchain_community.chat_message_histories import MongoDBChatMessageHistory

        message_history = MongoDBChatMessageHistory(
            connection_string=mongodb_uri,
            session_id="demo-session",
            database_name=mongodb_db,
            collection_name="chat_history"
        )

        memory = ConversationBufferMemory(
            chat_memory=message_history,
            return_messages=True
        )

        # Test save
        memory.save_context(
            {"input": "Testing MongoDB memory"},
            {"output": "MongoDB is working!"}
        )

        print("\n✅ Successfully connected to MongoDB and saved message!")

    except Exception as e:
        print(f"\n⚠️  MongoDB not available: {e}")


def demonstrate_zep_memory():
    """
    5. ZepMemory
    Uses Zep for long-term memory management with automatic summarization
    Best for: Production applications needing sophisticated memory
    """
    print("\n\n" + "=" * 50)
    print("5. ZepMemory")
    print("=" * 50)
    print("Description: Long-term memory with automatic summarization\n")

    zep_url = os.getenv("ZEP_API_URL", "http://localhost:8000")

    print(f"Zep Configuration:")
    print(f"  API URL: {zep_url}")
    print("\n⚠️  Requires Zep server running")
    print("Start Zep: docker run -d -p 8000:8000 ghcr.io/getzep/zep:latest\n")

    example_code = """
# With Zep running:
from langchain_community.memory.zep_memory import ZepMemory
from langchain.chains import ConversationChain

memory = ZepMemory(
    session_id="user-session-999",
    url="http://localhost:8000",
    api_key=None,  # Optional
    memory_key="history"
)

chain = ConversationChain(llm=llm, memory=memory)

# Zep automatically:
# - Extracts entities
# - Summarizes conversations
# - Enriches memory with metadata
# - Provides semantic search over history

await chain.predict(input="My name is Alice")

# Zep enriches this with:
# - Entity extraction: { name: 'Alice', type: 'person' }
# - Fact extraction
# - Session summarization
"""

    print("Example Code:")
    print(example_code)

    print("\nKey Features:")
    print("- Automatic conversation summarization")
    print("- Entity extraction and tracking")
    print("- Fact extraction from conversations")
    print("- Vector search over conversation history")
    print("- Session management and metadata")

    print("\nUse case: Production chatbots, customer service, complex conversations")


def main():
    """Main execution function"""
    print("🧠 LangChain External Storage Memory Types (Python)")
    print("=" * 60)

    try:
        demonstrate_redis_memory()
        demonstrate_sql_memory()
        demonstrate_file_memory()
        demonstrate_mongodb_memory()
        demonstrate_zep_memory()

        print("\n\n✅ All external storage memory demonstrations completed!")
        print("\n📝 Note: Some examples require external services (Redis, MongoDB, Zep)")
        print("   See the code comments for setup instructions.")

    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
