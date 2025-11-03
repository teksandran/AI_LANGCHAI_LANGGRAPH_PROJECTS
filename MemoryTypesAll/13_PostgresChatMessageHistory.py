"""
PostgresChatMessageHistory - Stores chat history in PostgreSQL
Relational database persistence with ACID guarantees
"""

from langchain.memory import ConversationBufferMemory
from langchain_community.chat_message_histories import PostgresChatMessageHistory
from langchain.chains import ConversationChain
from langchain_openai import ChatOpenAI
import os
from dotenv import load_dotenv

load_dotenv()

def demo_postgres_chat_message_history():
    """
    PostgresChatMessageHistory uses PostgreSQL for persistent storage.
    Best for: Enterprise applications, complex queries, ACID compliance
    Limitations: Requires PostgreSQL server, setup overhead

    NOTE: Requires PostgreSQL server. Install: pip install psycopg2-binary
    Connection string format: postgresql://user:password@localhost:5432/dbname
    """

    print("=" * 60)
    print("POSTGRES CHAT MESSAGE HISTORY SETUP")
    print("=" * 60)

    # PostgreSQL connection details
    connection_string = os.getenv(
        "POSTGRES_CONNECTION_STRING",
        "postgresql://postgres:password@localhost:5432/chathistory"
    )

    print(f"🗄️  PostgreSQL Connection")
    print("\n⚠️  NOTE: This demo requires a running PostgreSQL server")
    print("   Docker: docker run -d -p 5432:5432 -e POSTGRES_PASSWORD=password postgres")
    print("   Or install locally: https://www.postgresql.org/download/")

    try:
        # Create PostgreSQL-backed message history
        session_id = "user_alice_postgres"

        message_history = PostgresChatMessageHistory(
            session_id=session_id,
            connection_string=connection_string
        )

        print(f"\n✓ Connected to PostgreSQL")
        print(f"✓ Session ID: {session_id}")

        # Clear any existing data
        message_history.clear()

        # Add messages
        message_history.add_user_message("I'm building a web application with PostgreSQL.")
        message_history.add_ai_message("PostgreSQL is a powerful relational database!")
        message_history.add_user_message("How do I optimize query performance?")
        message_history.add_ai_message("Use indexes, analyze query plans, and optimize table design.")

        print("\n✓ Messages stored in PostgreSQL")

        # Retrieve messages
        print("\n" + "=" * 60)
        print("RETRIEVING MESSAGES FROM POSTGRES")
        print("=" * 60)

        messages = message_history.messages
        for i, msg in enumerate(messages, 1):
            msg_type = "User" if msg.type == "human" else "AI"
            print(f"{i}. {msg_type}: {msg.content}")

        print("\n" + "=" * 60)
        print("INTEGRATED WITH CONVERSATION CHAIN")
        print("=" * 60)

        llm = ChatOpenAI(temperature=0.7, model="gpt-3.5-turbo")

        # Create new session
        db_session = "database_discussion"

        memory = ConversationBufferMemory(
            chat_memory=PostgresChatMessageHistory(
                session_id=db_session,
                connection_string=connection_string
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
            "What are PostgreSQL indexes?",
            "Explain B-tree vs Hash indexes",
            "How do I monitor database performance?",
        ]

        for prompt in prompts:
            print(f"\n{'='*60}")
            response = conversation.predict(input=prompt)
            print(f"User: {prompt}")
            print(f"Bot: {response[:150]}...")

        print("\n✓ Conversation persisted in PostgreSQL")

        print("\n" + "=" * 60)
        print("ENTERPRISE USE CASE: MULTI-TENANT SYSTEM")
        print("=" * 60)

        # Create sessions for different tenants/users
        tenants = [
            ("tenant_company_a_user_1", "How do I set up database replication?"),
            ("tenant_company_b_user_5", "What are the best backup strategies?"),
            ("tenant_company_c_user_2", "Explain connection pooling"),
        ]

        for session_id, message in tenants:
            history = PostgresChatMessageHistory(
                session_id=session_id,
                connection_string=connection_string
            )
            history.clear()
            history.add_user_message(message)
            history.add_ai_message(f"I'll help you with {message.lower()}")
            print(f"✓ Created session: {session_id}")

        print("\n" + "=" * 60)
        print("ADVANCED: CUSTOM TABLE AND SCHEMA")
        print("=" * 60)

        # You can use custom table names
        custom_session = "custom_table_session"

        custom_history = PostgresChatMessageHistory(
            session_id=custom_session,
            connection_string=connection_string,
            table_name="custom_chat_messages"  # Custom table name
        )

        custom_history.add_user_message("Using custom table name")
        custom_history.add_ai_message("Messages stored in custom_chat_messages table")

        print(f"✓ Created history with custom table: custom_chat_messages")

        print("\n" + "=" * 60)
        print("DATABASE BENEFITS")
        print("=" * 60)
        print("✓ ACID compliance for data integrity")
        print("✓ Complex queries across sessions")
        print("✓ Join with user/tenant tables")
        print("✓ Full-text search capabilities")
        print("✓ Backup and recovery built-in")
        print("✓ Suitable for auditing and compliance")
        print("✓ Scalable with replication")

        print("\n" + "=" * 60)
        print("QUERYING ACROSS SESSIONS (SQL)")
        print("=" * 60)

        print("\nExample SQL queries you can run:")
        print("""
-- Find all sessions for a tenant
SELECT DISTINCT session_id
FROM message_store
WHERE session_id LIKE 'tenant_company_a%';

-- Count messages per session
SELECT session_id, COUNT(*) as message_count
FROM message_store
GROUP BY session_id;

-- Search message content
SELECT session_id, message->>'data'->>'content' as content
FROM message_store
WHERE message->>'data'->>'content' ILIKE '%database%';

-- Get recent sessions
SELECT DISTINCT session_id
FROM message_store
WHERE created_at > NOW() - INTERVAL '7 days';
        """)

        print("\n" + "=" * 60)
        print("USE CASE: ANALYTICS AND REPORTING")
        print("=" * 60)

        print("\n📊 PostgreSQL enables:")
        print("  - Track conversation metrics")
        print("  - Analyze user patterns")
        print("  - Generate reports")
        print("  - Compliance auditing")
        print("  - Data export for ML training")

        print("\n" + "=" * 60)
        print("SESSION CLEANUP")
        print("=" * 60)

        # Clean up test sessions
        cleanup_sessions = [session_id, db_session, custom_session] + [t[0] for t in tenants]

        for sess_id in cleanup_sessions:
            try:
                hist = PostgresChatMessageHistory(
                    session_id=sess_id,
                    connection_string=connection_string
                )
                hist.clear()
                print(f"✓ Cleaned: {sess_id}")
            except:
                pass

    except Exception as e:
        print(f"\n❌ Error: {e}")
        print("\n⚠️  Setup Required:")
        print("\n1. Install PostgreSQL:")
        print("   Docker: docker run -d -p 5432:5432 -e POSTGRES_PASSWORD=password -e POSTGRES_DB=chathistory postgres")
        print("   Or download: https://www.postgresql.org/download/")
        print("\n2. Install Python package:")
        print("   pip install psycopg2-binary")
        print("\n3. Set connection string in .env:")
        print("   POSTGRES_CONNECTION_STRING=postgresql://postgres:password@localhost:5432/chathistory")

if __name__ == "__main__":
    print("\n" + "🗄️  PostgresChatMessageHistory Demo 🗄️".center(60))
    print("=" * 60)
    demo_postgres_chat_message_history()
    print("\n✅ Demo completed!")
