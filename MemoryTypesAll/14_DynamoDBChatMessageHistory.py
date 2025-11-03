"""
DynamoDBChatMessageHistory - Stores chat history in AWS DynamoDB
Serverless NoSQL database with automatic scaling
"""

from langchain.memory import ConversationBufferMemory
from langchain_community.chat_message_histories import DynamoDBChatMessageHistory
from langchain.chains import ConversationChain
from langchain_openai import ChatOpenAI
import os
from dotenv import load_dotenv

load_dotenv()

def demo_dynamodb_chat_message_history():
    """
    DynamoDBChatMessageHistory uses AWS DynamoDB for persistent storage.
    Best for: Serverless applications, AWS ecosystem, global distribution
    Limitations: Requires AWS account, data transfer costs

    NOTE: Requires AWS credentials and DynamoDB setup
    Install: pip install boto3
    """

    print("=" * 60)
    print("DYNAMODB CHAT MESSAGE HISTORY SETUP")
    print("=" * 60)

    # AWS DynamoDB configuration
    table_name = os.getenv("DYNAMODB_TABLE_NAME", "ChatMessageHistory")
    aws_region = os.getenv("AWS_REGION", "us-east-1")

    print(f"📦 DynamoDB Table: {table_name}")
    print(f"🌍 AWS Region: {aws_region}")
    print("\n⚠️  NOTE: This demo requires AWS credentials and DynamoDB table")

    try:
        # Create DynamoDB-backed message history
        session_id = "user_alice_dynamodb"

        message_history = DynamoDBChatMessageHistory(
            table_name=table_name,
            session_id=session_id,
        )

        print(f"\n✓ Connected to DynamoDB")
        print(f"✓ Session ID: {session_id}")

        # Add messages
        message_history.add_user_message("I'm building a serverless application on AWS.")
        message_history.add_ai_message("Great choice! AWS Lambda and DynamoDB work well together.")
        message_history.add_user_message("How do I optimize DynamoDB costs?")
        message_history.add_ai_message("Use on-demand pricing, implement TTL, and optimize queries.")

        print("\n✓ Messages stored in DynamoDB")

        # Retrieve messages
        print("\n" + "=" * 60)
        print("RETRIEVING MESSAGES FROM DYNAMODB")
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
        serverless_session = "serverless_architecture_chat"

        memory = ConversationBufferMemory(
            chat_memory=DynamoDBChatMessageHistory(
                table_name=table_name,
                session_id=serverless_session,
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
            "What is AWS Lambda?",
            "How does DynamoDB auto-scaling work?",
            "Explain DynamoDB streams",
        ]

        for prompt in prompts:
            print(f"\n{'='*60}")
            response = conversation.predict(input=prompt)
            print(f"User: {prompt}")
            print(f"Bot: {response[:150]}...")

        print("\n✓ Conversation persisted in DynamoDB")

        print("\n" + "=" * 60)
        print("SERVERLESS APPLICATION PATTERN")
        print("=" * 60)

        # Multi-region session example
        sessions = [
            ("global_user_us_east", "User from US East"),
            ("global_user_eu_west", "User from EU West"),
            ("global_user_ap_south", "User from Asia Pacific"),
        ]

        for session_id, description in sessions:
            history = DynamoDBChatMessageHistory(
                table_name=table_name,
                session_id=session_id,
            )
            history.add_user_message(f"Hello from {description}")
            history.add_ai_message(f"Welcome! Your session is globally distributed.")
            print(f"✓ Created global session: {session_id}")

        print("\n" + "=" * 60)
        print("TTL (TIME TO LIVE) CONFIGURATION")
        print("=" * 60)

        print("\n⏰ Configure TTL in DynamoDB console:")
        print("  1. Go to DynamoDB table")
        print("  2. Enable TTL on 'ttl' attribute")
        print("  3. Messages auto-delete after expiration")

        # Example with TTL
        ttl_session = "temporary_chat_session"
        from datetime import datetime, timedelta
        import time

        ttl_history = DynamoDBChatMessageHistory(
            table_name=table_name,
            session_id=ttl_session,
        )

        # Note: Actual TTL implementation requires table configuration
        ttl_history.add_user_message("This message will expire")
        print(f"\n✓ Created session with TTL: {ttl_session}")

        print("\n" + "=" * 60)
        print("DYNAMODB ADVANTAGES")
        print("=" * 60)
        print("✓ Fully managed, serverless")
        print("✓ Automatic scaling (pay per request)")
        print("✓ Global tables for multi-region")
        print("✓ Built-in TTL for automatic cleanup")
        print("✓ Millisecond latency at any scale")
        print("✓ ACID transactions support")
        print("✓ Point-in-time recovery")
        print("✓ Encryption at rest")

        print("\n" + "=" * 60)
        print("USE CASE: MULTI-TENANT SAAS")
        print("=" * 60)

        # Tenant isolation pattern
        def create_tenant_session(tenant_id: str, user_id: str):
            """Create isolated session per tenant."""
            session_id = f"tenant_{tenant_id}_user_{user_id}"

            return DynamoDBChatMessageHistory(
                table_name=table_name,
                session_id=session_id,
            )

        # Create sessions for different tenants
        print("\n🏢 Creating tenant sessions:")

        tenants_data = [
            ("acme_corp", "user_123"),
            ("tech_start", "user_456"),
            ("global_inc", "user_789"),
        ]

        for tenant, user in tenants_data:
            tenant_history = create_tenant_session(tenant, user)
            tenant_history.add_user_message(f"Message from {tenant}")
            print(f"✓ Created: tenant_{tenant}_user_{user}")

        print("\n" + "=" * 60)
        print("COST OPTIMIZATION STRATEGIES")
        print("=" * 60)

        print("""
1. Use On-Demand Pricing:
   - Pay per request
   - No capacity planning needed
   - Good for unpredictable workloads

2. Enable TTL:
   - Auto-delete old messages
   - Reduce storage costs
   - No additional charge

3. Use Sparse Indexes:
   - Only index necessary attributes
   - Reduce storage and query costs

4. Batch Operations:
   - Use BatchWriteItem for bulk operations
   - Reduce API calls

5. Compress Long Messages:
   - Store compressed content
   - Reduce storage and transfer costs
        """)

        print("\n" + "=" * 60)
        print("MONITORING AND METRICS")
        print("=" * 60)

        print("""
CloudWatch Metrics to Monitor:
- ConsumedReadCapacityUnits
- ConsumedWriteCapacityUnits
- UserErrors
- SystemErrors
- ThrottledRequests
- ConditionalCheckFailedRequests
        """)

        print("\n" + "=" * 60)
        print("SESSION CLEANUP")
        print("=" * 60)

        # Note: In production, use TTL instead of manual cleanup
        cleanup_sessions = [
            session_id,
            serverless_session,
            ttl_session
        ] + [f"tenant_{t}_user_{u}" for t, u in tenants_data]

        print("\n⚠️  In production, use DynamoDB TTL for automatic cleanup")
        print("Manual cleanup for demo sessions:")

        for sess_id in cleanup_sessions[:3]:  # Clean first few as example
            try:
                hist = DynamoDBChatMessageHistory(
                    table_name=table_name,
                    session_id=sess_id,
                )
                hist.clear()
                print(f"✓ Cleaned: {sess_id}")
            except:
                pass

    except Exception as e:
        print(f"\n❌ Error: {e}")
        print("\n⚠️  Setup Required:")
        print("\n1. Install boto3:")
        print("   pip install boto3")
        print("\n2. Configure AWS credentials:")
        print("   aws configure")
        print("   Or set environment variables:")
        print("   AWS_ACCESS_KEY_ID=your_key")
        print("   AWS_SECRET_ACCESS_KEY=your_secret")
        print("\n3. Create DynamoDB table:")
        print("""
   aws dynamodb create-table \\
       --table-name ChatMessageHistory \\
       --attribute-definitions \\
           AttributeName=SessionId,AttributeType=S \\
       --key-schema \\
           AttributeName=SessionId,KeyType=HASH \\
       --billing-mode PAY_PER_REQUEST \\
       --region us-east-1
        """)
        print("\n4. Set environment variables in .env:")
        print("   DYNAMODB_TABLE_NAME=ChatMessageHistory")
        print("   AWS_REGION=us-east-1")

if __name__ == "__main__":
    print("\n" + "☁️  DynamoDBChatMessageHistory Demo ☁️".center(60))
    print("=" * 60)
    demo_dynamodb_chat_message_history()
    print("\n✅ Demo completed!")
