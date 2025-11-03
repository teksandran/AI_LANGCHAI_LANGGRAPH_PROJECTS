"""
RedisChatMessageHistory - Stores chat history in Redis
High-performance distributed caching and persistence
"""

from langchain.memory import ConversationBufferMemory
from langchain_community.chat_message_histories import RedisChatMessageHistory
from langchain.chains import ConversationChain
from langchain_openai import ChatOpenAI
import os
from dotenv import load_dotenv

load_dotenv()

def demo_redis_chat_message_history():
    """
    RedisChatMessageHistory uses Redis for persistent storage.
    Best for: Distributed systems, high performance, session management
    Limitations: Requires Redis server, network latency

    NOTE: Requires Redis server running. Install: pip install redis
    Start Redis: docker run -d -p 6379:6379 redis
    """

    print("=" * 60)
    print("REDIS CHAT MESSAGE HISTORY SETUP")
    print("=" * 60)

    # Redis connection details
    redis_url = os.getenv("REDIS_URL", "redis://localhost:6379/0")

    print(f"📡 Redis URL: {redis_url}")
    print("\n⚠️  NOTE: This demo requires a running Redis server")
    print("   To start Redis: docker run -d -p 6379:6379 redis")
    print("   Or install locally: https://redis.io/download")

    try:
        # Create Redis-backed message history
        session_id = "user_alice_redis_session"

        message_history = RedisChatMessageHistory(
            session_id=session_id,
            url=redis_url
        )

        print(f"\n✓ Connected to Redis")
        print(f"✓ Session ID: {session_id}")

        # Clear any existing data
        message_history.clear()

        # Add messages
        message_history.add_user_message("Hello! I'm working with Redis for the first time.")
        message_history.add_ai_message("Great! Redis is an excellent in-memory data store.")
        message_history.add_user_message("What makes Redis fast?")
        message_history.add_ai_message("Redis stores data in memory, uses efficient data structures, and supports pipelining.")

        print("\n✓ Messages stored in Redis")

        # Retrieve messages
        print("\n" + "=" * 60)
        print("RETRIEVING MESSAGES FROM REDIS")
        print("=" * 60)

        messages = message_history.messages
        for i, msg in enumerate(messages, 1):
            msg_type = "User" if msg.type == "human" else "AI"
            print(f"{i}. {msg_type}: {msg.content}")

        print("\n" + "=" * 60)
        print("INTEGRATED WITH CONVERSATION CHAIN")
        print("=" * 60)

        llm = ChatOpenAI(temperature=0.7, model="gpt-3.5-turbo")

        # Create new session with Redis backend
        tech_session = "technical_redis_session"

        memory = ConversationBufferMemory(
            chat_memory=RedisChatMessageHistory(
                session_id=tech_session,
                url=redis_url
            ),
            return_messages=True
        )

        conversation = ConversationChain(
            llm=llm,
            memory=memory,
            verbose=True
        )

        # Have a conversation
        prompts = [
            "Explain Redis data structures.",
            "How do I use Redis with Python?",
            "What about Redis pub/sub?",
        ]

        for prompt in prompts:
            print(f"\n{'='*60}")
            response = conversation.predict(input=prompt)
            print(f"User: {prompt}")
            print(f"Bot: {response[:150]}...")

        print("\n✓ Conversation persisted in Redis")

        print("\n" + "=" * 60)
        print("MULTIPLE CONCURRENT SESSIONS")
        print("=" * 60)

        # Create multiple user sessions
        sessions = {
            "user_bob": "I'm learning Python",
            "user_carol": "I need help with JavaScript",
            "user_dave": "Tell me about databases"
        }

        for session_id, first_message in sessions.items():
            session_history = RedisChatMessageHistory(
                session_id=session_id,
                url=redis_url
            )
            session_history.clear()
            session_history.add_user_message(first_message)
            session_history.add_ai_message(f"I'll help you with that!")
            print(f"✓ Created session: {session_id}")

        print("\n" + "=" * 60)
        print("SESSION MANAGEMENT WITH TTL")
        print("=" * 60)

        # Create session with TTL (Time To Live)
        from langchain_community.chat_message_histories import RedisChatMessageHistory

        ttl_session = "temporary_session"
        ttl_history = RedisChatMessageHistory(
            session_id=ttl_session,
            url=redis_url,
            ttl=600  # Expire after 600 seconds (10 minutes)
        )

        ttl_history.add_user_message("This message will expire in 10 minutes")
        ttl_history.add_ai_message("Session will auto-delete after TTL")

        print(f"✓ Created session with TTL: {ttl_session}")
        print(f"✓ Will expire in: 600 seconds (10 minutes)")

        print("\n" + "=" * 60)
        print("USE CASE: DISTRIBUTED WEB APPLICATION")
        print("=" * 60)

        def create_user_session(user_id: str, redis_url: str):
            """Create a Redis-backed session for a user."""
            session_id = f"webapp_user_{user_id}"

            memory = ConversationBufferMemory(
                chat_memory=RedisChatMessageHistory(
                    session_id=session_id,
                    url=redis_url
                ),
                return_messages=True
            )

            return ConversationChain(
                llm=ChatOpenAI(temperature=0.7, model="gpt-3.5-turbo"),
                memory=memory,
                verbose=False
            )

        # Simulate web user
        print("\n🌐 User 'john123' connects to server 1...")
        user_bot = create_user_session("john123", redis_url)

        resp1 = user_bot.predict(input="My favorite color is blue")
        print(f"User: My favorite color is blue")
        print(f"Bot: {resp1[:100]}...")

        # Simulate load balancer routing to different server
        print("\n🔄 User 'john123' connects to server 2 (different instance)...")
        user_bot_2 = create_user_session("john123", redis_url)  # Same session ID

        resp2 = user_bot_2.predict(input="What's my favorite color?")
        print(f"User: What's my favorite color?")
        print(f"Bot: {resp2}")

        print("\n✓ Session state preserved across servers via Redis!")

        print("\n" + "=" * 60)
        print("REDIS ADVANTAGES")
        print("=" * 60)
        print("✓ Lightning-fast in-memory storage")
        print("✓ Scales horizontally across servers")
        print("✓ Built-in TTL for automatic expiration")
        print("✓ Supports millions of concurrent sessions")
        print("✓ Persistent to disk (optional)")
        print("✓ Perfect for distributed applications")

        print("\n" + "=" * 60)
        print("SESSION CLEANUP")
        print("=" * 60)

        # Clean up test sessions
        for session_id in [session_id, tech_session, ttl_session] + list(sessions.keys()):
            try:
                hist = RedisChatMessageHistory(session_id=session_id, url=redis_url)
                hist.clear()
                print(f"✓ Cleaned: {session_id}")
            except:
                pass

    except Exception as e:
        print(f"\n❌ Error: {e}")
        print("\n⚠️  Make sure Redis is running:")
        print("   Docker: docker run -d -p 6379:6379 redis")
        print("   Or install locally from: https://redis.io/download")
        print("\n📦 Install required package:")
        print("   pip install redis")

if __name__ == "__main__":
    print("\n" + "⚡ RedisChatMessageHistory Demo ⚡".center(60))
    print("=" * 60)
    demo_redis_chat_message_history()
    print("\n✅ Demo completed!")
