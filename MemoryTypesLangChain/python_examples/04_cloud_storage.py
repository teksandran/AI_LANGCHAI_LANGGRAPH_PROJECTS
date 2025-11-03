"""
Cloud Storage Memory Types in LangChain (Python)

This file demonstrates cloud-based memory storage:
1. PostgresChatMessageHistory
2. DynamoDBChatMessageHistory
3. AstraDBChatMessageHistory
"""

import os
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain.memory import ConversationBufferMemory

# Load environment variables
load_dotenv()

llm = ChatOpenAI(
    temperature=0.7,
    model_name="gpt-3.5-turbo",
    openai_api_key=os.getenv("OPENAI_API_KEY")
)


def demonstrate_postgres_memory():
    """
    1. PostgresChatMessageHistory
    Stores chat history in PostgreSQL database
    Best for: Enterprise applications with existing PostgreSQL infrastructure
    """
    print("\n" + "=" * 50)
    print("1. PostgresChatMessageHistory")
    print("=" * 50)
    print("Description: Persists chat history in PostgreSQL\n")

    postgres_host = os.getenv("POSTGRES_HOST", "localhost")
    postgres_port = os.getenv("POSTGRES_PORT", "5432")
    postgres_db = os.getenv("POSTGRES_DATABASE", "langchain_db")

    print(f"PostgreSQL Configuration:")
    print(f"  Host: {postgres_host}")
    print(f"  Port: {postgres_port}")
    print(f"  Database: {postgres_db}")
    print("\n⚠️  Requires PostgreSQL server running")
    print("Start Postgres: docker run -d -p 5432:5432 -e POSTGRES_PASSWORD=mypassword postgres:latest\n")

    setup_sql = """
-- Database Setup
CREATE TABLE IF NOT EXISTS message_store (
    id SERIAL PRIMARY KEY,
    session_id VARCHAR(255) NOT NULL,
    message_type VARCHAR(50) NOT NULL,
    content TEXT NOT NULL,
    additional_kwargs JSONB,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create index for faster queries
CREATE INDEX IF NOT EXISTS idx_session_id ON message_store(session_id);
CREATE INDEX IF NOT EXISTS idx_session_created ON message_store(session_id, created_at);
"""

    print("--- SQL Setup ---")
    print(setup_sql)

    example_code = """
# With PostgreSQL running:
from langchain_community.chat_message_histories import PostgresChatMessageHistory
from langchain.memory import ConversationBufferMemory

# PostgreSQL connection string
connection_string = "postgresql://user:password@localhost:5432/langchain_db"

message_history = PostgresChatMessageHistory(
    connection_string=connection_string,
    session_id="user-session-123",
    table_name="message_store"
)

memory = ConversationBufferMemory(
    chat_memory=message_history,
    return_messages=True
)

# Save messages - automatically persisted to Postgres
memory.save_context(
    {"input": "What are the benefits of PostgreSQL?"},
    {"output": "PostgreSQL offers ACID compliance, advanced indexing, and JSON support."}
)

# Messages are queryable with SQL
# Example: Query analytics
import psycopg2
conn = psycopg2.connect(connection_string)
cur = conn.cursor()
cur.execute('''
    SELECT
        session_id,
        COUNT(*) as message_count,
        MIN(created_at) as first_message,
        MAX(created_at) as last_message
    FROM message_store
    GROUP BY session_id
    ORDER BY last_message DESC
''')
results = cur.fetchall()
"""

    print("\n--- Example Code ---")
    print(example_code)

    print("\n✅ Benefits:")
    print("- ACID compliance for data integrity")
    print("- Advanced querying with SQL")
    print("- Full-text search capabilities")
    print("- JSON/JSONB support for metadata")
    print("- Robust backup and replication")
    print("- Excellent for analytics on conversation data")

    print("\n📊 Use Cases:")
    print("- Enterprise chatbots")
    print("- Customer service platforms")
    print("- Compliance-heavy applications")
    print("- Multi-tenant SaaS applications")

    # Try to actually connect if PostgreSQL is available
    try:
        from langchain_community.chat_message_histories import PostgresChatMessageHistory

        postgres_url = os.getenv("POSTGRES_URL")
        if postgres_url:
            message_history = PostgresChatMessageHistory(
                connection_string=postgres_url,
                session_id="demo-session",
                table_name="message_store"
            )

            memory = ConversationBufferMemory(
                chat_memory=message_history,
                return_messages=True
            )

            # Test save
            memory.save_context(
                {"input": "Testing PostgreSQL memory"},
                {"output": "PostgreSQL is working!"}
            )

            print("\n✅ Successfully connected to PostgreSQL and saved message!")

    except Exception as e:
        print(f"\n⚠️  PostgreSQL not available: {e}")


def demonstrate_dynamodb_memory():
    """
    2. DynamoDBChatMessageHistory
    Stores chat history in AWS DynamoDB
    Best for: AWS-based applications needing serverless, scalable storage
    """
    print("\n\n" + "=" * 50)
    print("2. DynamoDBChatMessageHistory")
    print("=" * 50)
    print("Description: Persists chat history in AWS DynamoDB\n")

    aws_region = os.getenv("AWS_REGION", "us-east-1")
    table_name = os.getenv("DYNAMODB_TABLE_NAME", "langchain_chat_history")

    print(f"DynamoDB Configuration:")
    print(f"  Region: {aws_region}")
    print(f"  Table: {table_name}")
    print("\n⚠️  Requires AWS credentials configured\n")

    table_definition = """
{
  "TableName": "langchain_chat_history",
  "KeySchema": [
    { "AttributeName": "SessionId", "KeyType": "HASH" },
    { "AttributeName": "MessageId", "KeyType": "RANGE" }
  ],
  "AttributeDefinitions": [
    { "AttributeName": "SessionId", "AttributeType": "S" },
    { "AttributeName": "MessageId", "AttributeType": "S" }
  ],
  "BillingMode": "PAY_PER_REQUEST",
  "StreamSpecification": {
    "StreamEnabled": true,
    "StreamViewType": "NEW_AND_OLD_IMAGES"
  }
}
"""

    print("--- DynamoDB Table Definition ---")
    print(table_definition)

    example_code = """
# With AWS credentials configured:
from langchain_community.chat_message_histories import DynamoDBChatMessageHistory
from langchain.memory import ConversationBufferMemory
import boto3

# Create message history with DynamoDB backend
message_history = DynamoDBChatMessageHistory(
    table_name="langchain_chat_history",
    session_id="user-session-456",
    boto3_session=boto3.Session(region_name="us-east-1")
)

memory = ConversationBufferMemory(
    chat_memory=message_history,
    return_messages=True
)

# Save messages - automatically persisted to DynamoDB
memory.save_context(
    {"input": "What makes DynamoDB special?"},
    {"output": "DynamoDB offers single-digit millisecond performance at any scale."}
)

# Advanced: Use DynamoDB Streams for real-time processing
# - Trigger Lambda functions on new messages
# - Replicate to analytics databases
# - Implement audit logging
"""

    print("\n--- Example Code ---")
    print(example_code)

    print("\n✅ Benefits:")
    print("- Fully managed, serverless")
    print("- Single-digit millisecond latency")
    print("- Virtually unlimited scalability")
    print("- Built-in backup and point-in-time recovery")
    print("- DynamoDB Streams for real-time reactions")
    print("- Global tables for multi-region deployment")

    print("\n📊 Use Cases:")
    print("- High-scale serverless applications")
    print("- Global applications (multi-region)")
    print("- Real-time chat applications")
    print("- IoT and gaming applications")
    print("- Applications with unpredictable traffic")

    aws_cli_commands = """
# Create table using AWS CLI
aws dynamodb create-table \\
  --table-name langchain_chat_history \\
  --attribute-definitions \\
    AttributeName=SessionId,AttributeType=S \\
    AttributeName=MessageId,AttributeType=S \\
  --key-schema \\
    AttributeName=SessionId,KeyType=HASH \\
    AttributeName=MessageId,KeyType=RANGE \\
  --billing-mode PAY_PER_REQUEST

# Enable Point-in-Time Recovery
aws dynamodb update-continuous-backups \\
  --table-name langchain_chat_history \\
  --point-in-time-recovery-specification \\
    PointInTimeRecoveryEnabled=true

# Enable TTL for automatic cleanup
aws dynamodb update-time-to-live \\
  --table-name langchain_chat_history \\
  --time-to-live-specification \\
    Enabled=true,AttributeName=ExpirationTime
"""

    print("\n--- AWS CLI Setup Commands ---")
    print(aws_cli_commands)


def demonstrate_astradb_memory():
    """
    3. AstraDBChatMessageHistory
    Stores chat history in DataStax Astra DB (Cassandra)
    Best for: Applications needing distributed, always-on database
    """
    print("\n\n" + "=" * 50)
    print("3. AstraDBChatMessageHistory")
    print("=" * 50)
    print("Description: Persists chat history in DataStax Astra DB\n")

    astra_endpoint = os.getenv("ASTRA_DB_API_ENDPOINT", "your-endpoint.apps.astra.datastax.com")
    astra_keyspace = os.getenv("ASTRA_DB_KEYSPACE", "langchain")

    print(f"Astra DB Configuration:")
    print(f"  API Endpoint: {astra_endpoint}")
    print(f"  Keyspace: {astra_keyspace}")
    print("\n⚠️  Requires DataStax Astra DB account")
    print("Sign up: https://astra.datastax.com\n")

    example_code = """
# With Astra DB configured:
from langchain_astradb import AstraDBChatMessageHistory
from langchain.memory import ConversationBufferMemory

message_history = AstraDBChatMessageHistory(
    session_id="user-session-789",
    api_endpoint=os.getenv("ASTRA_DB_API_ENDPOINT"),
    token=os.getenv("ASTRA_DB_APPLICATION_TOKEN"),
    namespace=os.getenv("ASTRA_DB_KEYSPACE")
)

memory = ConversationBufferMemory(
    chat_memory=message_history,
    return_messages=True
)

# Save messages - automatically replicated across data centers
memory.save_context(
    {"input": "What is Cassandra good for?"},
    {"output": "Cassandra excels at handling massive amounts of data with no single point of failure."}
)

# Astra DB features:
# - Multi-region, multi-cloud deployment
# - Always-on availability (99.99% SLA)
# - Linear scalability
# - Vector search capabilities (for semantic memory)
# - Built-in GraphQL and REST APIs
"""

    print("--- Example Code ---")
    print(example_code)

    print("\n✅ Benefits:")
    print("- Zero-downtime, always available")
    print("- Multi-region, multi-cloud")
    print("- Linear scalability (write-optimized)")
    print("- Vector search for semantic memory")
    print("- Pay-per-use pricing with generous free tier")
    print("- Built-in GraphQL and REST APIs")

    print("\n📊 Use Cases:")
    print("- Global-scale applications")
    print("- IoT and time-series data")
    print("- Applications requiring 99.99% uptime")
    print("- Hybrid semantic + conversation memory")
    print("- Event sourcing and audit logs")


def show_comparison_table():
    """Comparison table of cloud storage options"""
    print("\n\n" + "=" * 50)
    print("Cloud Storage Comparison")
    print("=" * 50 + "\n")

    comparison = """
┌─────────────┬──────────────┬──────────────┬──────────────┐
│   Feature   │  PostgreSQL  │   DynamoDB   │   Astra DB   │
├─────────────┼──────────────┼──────────────┼──────────────┤
│ Type        │ Relational   │ Key-Value    │ Wide-Column  │
│ Hosting     │ Self/Cloud   │ AWS Only     │ Multi-Cloud  │
│ Scale       │ Vertical++   │ Unlimited    │ Unlimited    │
│ Latency     │ ~10ms        │ <10ms        │ ~10ms        │
│ Queries     │ SQL (rich)   │ Limited      │ CQL + APIs   │
│ Setup       │ Medium       │ Easy         │ Easy         │
│ Cost        │ $-$$         │ $$-$$$       │ $-$$         │
│ Free Tier   │ Varies       │ 25GB         │ 25GB         │
│ Best For    │ Analytics    │ Serverless   │ Global Apps  │
└─────────────┴──────────────┴──────────────┴──────────────┘

Recommendation Guide:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Choose PostgreSQL if:
  ✓ You need complex queries and analytics
  ✓ You want full-text search
  ✓ You have existing PostgreSQL infrastructure
  ✓ You need strong consistency guarantees
  ✓ You want to run on-premise or any cloud

Choose DynamoDB if:
  ✓ You're building on AWS
  ✓ You need serverless architecture
  ✓ You have unpredictable traffic patterns
  ✓ You want single-digit millisecond latency
  ✓ You need virtually unlimited scale

Choose Astra DB if:
  ✓ You need multi-region, multi-cloud deployment
  ✓ You require 99.99% uptime SLA
  ✓ You want built-in vector search
  ✓ You need linear write scalability
  ✓ You're building a global application
"""

    print(comparison)


def main():
    """Main execution function"""
    print("🧠 LangChain Cloud Storage Memory Types (Python)")
    print("=" * 60)

    try:
        demonstrate_postgres_memory()
        demonstrate_dynamodb_memory()
        demonstrate_astradb_memory()
        show_comparison_table()

        print("\n\n✅ All cloud storage memory demonstrations completed!")
        print("\n📝 Note: These examples require cloud service accounts")
        print("   See the documentation for each service for setup instructions.")

    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
