/**
 * Cloud Storage Memory Types in LangChain
 *
 * This file demonstrates cloud-based memory storage:
 * 1. PostgresChatMessageHistory
 * 2. DynamoDBChatMessageHistory
 * 3. AstraDBChatMessageHistory
 */

import { config } from 'dotenv';
import { ChatOpenAI } from '@langchain/openai';
import { BufferMemory } from 'langchain/memory';
import { ChatMessageHistory } from 'langchain/stores/message/in_memory';
import { HumanMessage, AIMessage } from '@langchain/core/messages';

config();

const llm = new ChatOpenAI({
  temperature: 0.7,
  modelName: 'gpt-3.5-turbo',
  openAIApiKey: process.env.OPENAI_API_KEY,
});

/**
 * 1. PostgresChatMessageHistory
 * Stores chat history in PostgreSQL database
 * Best for: Enterprise applications with existing PostgreSQL infrastructure
 */
async function demonstratePostgresMemory() {
  console.log('\n========== 1. PostgresChatMessageHistory ==========');
  console.log('Description: Persists chat history in PostgreSQL\n');

  console.log('PostgreSQL Configuration:');
  console.log(`Host: ${process.env.POSTGRES_HOST || 'localhost'}`);
  console.log(`Port: ${process.env.POSTGRES_PORT || '5432'}`);
  console.log(`Database: ${process.env.POSTGRES_DATABASE || 'langchain_db'}`);
  console.log('\n⚠️  Requires PostgreSQL server running');
  console.log('Start Postgres: docker run -d -p 5432:5432 -e POSTGRES_PASSWORD=mypassword postgres:latest\n');

  const setupSQL = `
-- Database Setup
CREATE TABLE IF NOT EXISTS message_store (
    id SERIAL PRIMARY KEY,
    session_id VARCHAR(255) NOT NULL,
    message_type VARCHAR(50) NOT NULL,
    content TEXT NOT NULL,
    additional_kwargs JSONB,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_session_id (session_id)
);

-- Create index for faster queries
CREATE INDEX IF NOT EXISTS idx_session_created
ON message_store(session_id, created_at);
`;

  console.log('--- SQL Setup ---');
  console.log(setupSQL);

  const exampleCode = `
// With PostgreSQL running:
import { PostgresChatMessageHistory } from '@langchain/community/stores/message/postgres';
import { BufferMemory } from 'langchain/memory';
import { Pool } from 'pg';

// Create PostgreSQL connection pool
const pool = new Pool({
  host: process.env.POSTGRES_HOST,
  port: process.env.POSTGRES_PORT,
  database: process.env.POSTGRES_DATABASE,
  user: process.env.POSTGRES_USER,
  password: process.env.POSTGRES_PASSWORD,
});

// Create message history with Postgres backend
const messageHistory = new PostgresChatMessageHistory({
  tableName: 'message_store',
  sessionId: 'user-session-123',
  pool: pool,
});

const memory = new BufferMemory({
  chatHistory: messageHistory,
  returnMessages: true,
});

// Save messages - automatically persisted to Postgres
await memory.saveContext(
  { input: 'What are the benefits of PostgreSQL?' },
  { output: 'PostgreSQL offers ACID compliance, advanced indexing, and JSON support.' }
);

// Messages are queryable with SQL
const result = await pool.query(
  'SELECT * FROM message_store WHERE session_id = $1 ORDER BY created_at',
  ['user-session-123']
);

console.log('Messages:', result.rows);

// Advanced: Query across all sessions
const analytics = await pool.query(\`
  SELECT
    session_id,
    COUNT(*) as message_count,
    MIN(created_at) as first_message,
    MAX(created_at) as last_message
  FROM message_store
  GROUP BY session_id
  ORDER BY last_message DESC
\`);
`;

  console.log('\n--- Example Code ---');
  console.log(exampleCode);

  console.log('\n✅ Benefits:');
  console.log('- ACID compliance for data integrity');
  console.log('- Advanced querying with SQL');
  console.log('- Full-text search capabilities');
  console.log('- JSON/JSONB support for metadata');
  console.log('- Robust backup and replication');
  console.log('- Excellent for analytics on conversation data');

  console.log('\n📊 Use Cases:');
  console.log('- Enterprise chatbots');
  console.log('- Customer service platforms');
  console.log('- Compliance-heavy applications');
  console.log('- Multi-tenant SaaS applications');
}

/**
 * 2. DynamoDBChatMessageHistory
 * Stores chat history in AWS DynamoDB
 * Best for: AWS-based applications needing serverless, scalable storage
 */
async function demonstrateDynamoDBMemory() {
  console.log('\n\n========== 2. DynamoDBChatMessageHistory ==========');
  console.log('Description: Persists chat history in AWS DynamoDB\n');

  console.log('DynamoDB Configuration:');
  console.log(`Region: ${process.env.AWS_REGION || 'us-east-1'}`);
  console.log(`Table: ${process.env.DYNAMODB_TABLE_NAME || 'langchain_chat_history'}`);
  console.log('\n⚠️  Requires AWS credentials configured\n');

  const tableDefinition = `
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
  },
  "Tags": [
    { "Key": "Application", "Value": "LangChain" }
  ]
}
`;

  console.log('--- DynamoDB Table Definition ---');
  console.log(tableDefinition);

  const exampleCode = `
// With AWS credentials configured:
import { DynamoDBChatMessageHistory } from '@langchain/community/stores/message/dynamodb';
import { BufferMemory } from 'langchain/memory';
import { DynamoDBClient } from '@aws-sdk/client-dynamodb';

// Create DynamoDB client
const client = new DynamoDBClient({
  region: process.env.AWS_REGION,
  credentials: {
    accessKeyId: process.env.AWS_ACCESS_KEY_ID,
    secretAccessKey: process.env.AWS_SECRET_ACCESS_KEY,
  },
});

// Create message history with DynamoDB backend
const messageHistory = new DynamoDBChatMessageHistory({
  tableName: 'langchain_chat_history',
  sessionId: 'user-session-456',
  partitionKey: 'SessionId',
  sortKey: 'MessageId',
  client: client,
});

const memory = new BufferMemory({
  chatHistory: messageHistory,
  returnMessages: true,
});

// Save messages - automatically persisted to DynamoDB
await memory.saveContext(
  { input: 'What makes DynamoDB special?' },
  { output: 'DynamoDB offers single-digit millisecond performance at any scale.' }
);

// Advanced: Use DynamoDB Streams for real-time processing
// Trigger Lambda functions on new messages
// Replicate to analytics databases
// Implement audit logging
`;

  console.log('\n--- Example Code ---');
  console.log(exampleCode);

  console.log('\n✅ Benefits:');
  console.log('- Fully managed, serverless');
  console.log('- Single-digit millisecond latency');
  console.log('- Virtually unlimited scalability');
  console.log('- Built-in backup and point-in-time recovery');
  console.log('- DynamoDB Streams for real-time reactions');
  console.log('- Global tables for multi-region deployment');

  console.log('\n📊 Use Cases:');
  console.log('- High-scale serverless applications');
  console.log('- Global applications (multi-region)');
  console.log('- Real-time chat applications');
  console.log('- IoT and gaming applications');
  console.log('- Applications with unpredictable traffic');

  const awsCliCommands = `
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
`;

  console.log('\n--- AWS CLI Setup Commands ---');
  console.log(awsCliCommands);
}

/**
 * 3. AstraDBChatMessageHistory
 * Stores chat history in DataStax Astra DB (Cassandra)
 * Best for: Applications needing distributed, always-on database
 */
async function demonstrateAstraDBMemory() {
  console.log('\n\n========== 3. AstraDBChatMessageHistory ==========');
  console.log('Description: Persists chat history in DataStax Astra DB\n');

  console.log('Astra DB Configuration:');
  console.log(`API Endpoint: ${process.env.ASTRA_DB_API_ENDPOINT || 'your-endpoint.apps.astra.datastax.com'}`);
  console.log(`Keyspace: ${process.env.ASTRA_DB_KEYSPACE || 'langchain'}`);
  console.log('\n⚠️  Requires DataStax Astra DB account');
  console.log('Sign up: https://astra.datastax.com\n');

  const tableSchema = `
-- Astra DB / Cassandra Schema
CREATE KEYSPACE IF NOT EXISTS langchain
  WITH replication = {
    'class': 'SimpleStrategy',
    'replication_factor': 3
  };

CREATE TABLE IF NOT EXISTS langchain.message_history (
  session_id TEXT,
  message_id TIMEUUID,
  message_type TEXT,
  content TEXT,
  metadata MAP<TEXT, TEXT>,
  created_at TIMESTAMP,
  PRIMARY KEY (session_id, message_id)
) WITH CLUSTERING ORDER BY (message_id DESC);

-- Create index for faster queries
CREATE INDEX IF NOT EXISTS ON langchain.message_history (created_at);
`;

  console.log('--- Astra DB Schema ---');
  console.log(tableSchema);

  const exampleCode = `
// With Astra DB configured:
import { AstraDBChatMessageHistory } from '@langchain/community/stores/message/astradb';
import { BufferMemory } from 'langchain/memory';
import { AstraDB } from '@datastax/astra-db-ts';

// Initialize Astra DB client
const astraClient = new AstraDB(
  process.env.ASTRA_DB_APPLICATION_TOKEN,
  process.env.ASTRA_DB_API_ENDPOINT,
  process.env.ASTRA_DB_KEYSPACE
);

// Create message history with Astra DB backend
const messageHistory = new AstraDBChatMessageHistory({
  client: astraClient,
  sessionId: 'user-session-789',
  collection: 'message_history',
});

const memory = new BufferMemory({
  chatHistory: messageHistory,
  returnMessages: true,
});

// Save messages - automatically replicated across data centers
await memory.saveContext(
  { input: 'What is Cassandra good for?' },
  { output: 'Cassandra excels at handling massive amounts of data with no single point of failure.' }
);

// Astra DB features:
// - Multi-region, multi-cloud deployment
// - Always-on availability (99.99% SLA)
// - Linear scalability
// - Vector search capabilities (for semantic memory)
// - Built-in GraphQL and REST APIs
`;

  console.log('\n--- Example Code ---');
  console.log(exampleCode);

  console.log('\n✅ Benefits:');
  console.log('- Zero-downtime, always available');
  console.log('- Multi-region, multi-cloud');
  console.log('- Linear scalability (write-optimized)');
  console.log('- Vector search for semantic memory');
  console.log('- Pay-per-use pricing with generous free tier');
  console.log('- Built-in GraphQL and REST APIs');

  console.log('\n📊 Use Cases:');
  console.log('- Global-scale applications');
  console.log('- IoT and time-series data');
  console.log('- Applications requiring 99.99% uptime');
  console.log('- Hybrid semantic + conversation memory');
  console.log('- Event sourcing and audit logs');

  const vectorSearchExample = `
// Astra DB also supports vector search for semantic memory
import { AstraDBVectorStore } from '@langchain/community/vectorstores/astradb';

const vectorStore = new AstraDBVectorStore(embeddings, {
  token: process.env.ASTRA_DB_APPLICATION_TOKEN,
  endpoint: process.env.ASTRA_DB_API_ENDPOINT,
  collection: 'semantic_memory',
  collectionOptions: {
    vector: {
      dimension: 1536, // OpenAI embedding dimension
      metric: 'cosine',
    },
  },
});

// Combine conversation history + semantic search
const semanticMemory = new VectorStoreRetrieverMemory({
  vectorStoreRetriever: vectorStore.asRetriever(5),
  memoryKey: 'semantic_context',
});

const conversationMemory = new BufferMemory({
  chatHistory: messageHistory,
  memoryKey: 'chat_history',
});

// Use both together
const combinedMemory = new CombinedMemory({
  memories: [conversationMemory, semanticMemory],
});
`;

  console.log('\n--- Vector Search Integration ---');
  console.log(vectorSearchExample);
}

/**
 * Comparison table of cloud storage options
 */
function showComparisonTable() {
  console.log('\n\n========== Cloud Storage Comparison ==========\n');

  const comparison = `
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
`;

  console.log(comparison);
}

/**
 * Main execution function
 */
async function main() {
  console.log('🧠 LangChain Cloud Storage Memory Types');
  console.log('========================================');

  try {
    await demonstratePostgresMemory();
    await demonstrateDynamoDBMemory();
    await demonstrateAstraDBMemory();
    showComparisonTable();

    console.log('\n\n✅ All cloud storage memory demonstrations completed!');
    console.log('\n📝 Note: These examples require cloud service accounts');
    console.log('   See the documentation for each service for setup instructions.');

  } catch (error) {
    console.error('❌ Error:', error.message);
    console.error('Stack:', error.stack);
  }
}

// Run the demonstrations
main();
