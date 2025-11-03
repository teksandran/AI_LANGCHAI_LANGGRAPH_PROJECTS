/**
 * External Storage Memory Types in LangChain
 *
 * This file demonstrates memory with external persistence:
 * 1. RedisChatMessageHistory
 * 2. SQLChatMessageHistory
 * 3. FileChatMessageHistory
 * 4. MongoDBChatMessageHistory
 * 5. ZepMemory
 */

import { config } from 'dotenv';
import { ChatOpenAI } from '@langchain/openai';
import { BufferMemory } from 'langchain/memory';
import { RedisChatMessageHistory } from '@langchain/redis';
import { ChatMessageHistory } from 'langchain/stores/message/in_memory';
import { ConversationChain } from 'langchain/chains';
import { promises as fs } from 'fs';
import { HumanMessage, AIMessage } from '@langchain/core/messages';

config();

const llm = new ChatOpenAI({
  temperature: 0.7,
  modelName: 'gpt-3.5-turbo',
  openAIApiKey: process.env.OPENAI_API_KEY,
});

/**
 * 1. RedisChatMessageHistory
 * Stores chat history in Redis for distributed applications
 * Best for: Scalable applications with multiple instances
 */
async function demonstrateRedisMemory() {
  console.log('\n========== 1. RedisChatMessageHistory ==========');
  console.log('Description: Persists chat history in Redis\n');

  try {
    // Redis configuration
    const redisConfig = {
      url: process.env.REDIS_URL || 'redis://localhost:6379',
    };

    console.log('Redis Configuration:');
    console.log(`URL: ${redisConfig.url}`);
    console.log('\n⚠️  Requires Redis server running');
    console.log('Start Redis: docker run -d -p 6379:6379 redis:latest\n');

    // Example implementation (requires Redis running)
    const exampleCode = `
// With Redis running:
import { RedisChatMessageHistory } from '@langchain/redis';
import { BufferMemory } from 'langchain/memory';

const messageHistory = new RedisChatMessageHistory({
  sessionId: 'user-123',
  config: { url: 'redis://localhost:6379' }
});

const memory = new BufferMemory({
  chatHistory: messageHistory,
  returnMessages: true,
});

// Save messages
await memory.saveContext(
  { input: 'Hello!' },
  { output: 'Hi there!' }
);

// Messages are now persisted in Redis
// Can be retrieved even after application restart
`;

    console.log('Example Code:', exampleCode);
    console.log('Use case: Multi-server deployments, session persistence');
    console.log('Benefits: High performance, automatic expiration, pub/sub support');

  } catch (error) {
    console.error('Note: Redis not available -', error.message);
    console.log('Install Redis to use this memory type');
  }
}

/**
 * 2. SQLChatMessageHistory
 * Stores chat history in SQL databases (SQLite, PostgreSQL, MySQL)
 * Best for: Applications with existing SQL infrastructure
 */
async function demonstrateSQLMemory() {
  console.log('\n\n========== 2. SQLChatMessageHistory ==========');
  console.log('Description: Persists chat history in SQL databases\n');

  try {
    // We'll use SQLite for this example (file-based, no server needed)
    const Database = await import('better-sqlite3');
    const db = new Database.default('./chat_history.db');

    // Create table for message history
    db.exec(`
      CREATE TABLE IF NOT EXISTS message_store (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        session_id TEXT NOT NULL,
        message_type TEXT NOT NULL,
        content TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
      )
    `);

    console.log('✅ Created SQLite database: chat_history.db');

    // Custom SQL message history implementation
    class SQLChatMessageHistory extends ChatMessageHistory {
      constructor(sessionId, database) {
        super();
        this.sessionId = sessionId;
        this.db = database;
      }

      async getMessages() {
        const rows = this.db.prepare(
          'SELECT * FROM message_store WHERE session_id = ? ORDER BY id'
        ).all(this.sessionId);

        return rows.map(row => {
          if (row.message_type === 'human') {
            return new HumanMessage(row.content);
          } else {
            return new AIMessage(row.content);
          }
        });
      }

      async addMessage(message) {
        const messageType = message._getType();
        this.db.prepare(
          'INSERT INTO message_store (session_id, message_type, content) VALUES (?, ?, ?)'
        ).run(this.sessionId, messageType, message.content);
      }

      async clear() {
        this.db.prepare('DELETE FROM message_store WHERE session_id = ?').run(this.sessionId);
      }
    }

    // Use SQL memory
    const messageHistory = new SQLChatMessageHistory('session-456', db);
    const memory = new BufferMemory({
      chatHistory: messageHistory,
      returnMessages: true,
    });

    // Save some messages
    await memory.saveContext(
      { input: 'What is SQL?' },
      { output: 'SQL is a language for managing databases.' }
    );

    await memory.saveContext(
      { input: 'Give me an example' },
      { output: 'SELECT * FROM users WHERE age > 18' }
    );

    console.log('\n✅ Saved messages to SQLite database');

    // Retrieve messages
    const messages = await messageHistory.getMessages();
    console.log('\nRetrieved messages from database:');
    messages.forEach((msg, i) => {
      console.log(`${i + 1}. [${msg._getType()}]: ${msg.content}`);
    });

    // Show database contents
    const allRows = db.prepare('SELECT * FROM message_store').all();
    console.log('\n--- Database Contents ---');
    console.log(JSON.stringify(allRows, null, 2));

    db.close();

  } catch (error) {
    console.error('Error:', error.message);
    console.log('Make sure better-sqlite3 is installed: npm install better-sqlite3');
  }
}

/**
 * 3. FileChatMessageHistory
 * Stores chat history in local JSON files
 * Best for: Development, testing, or single-user applications
 */
async function demonstrateFileMemory() {
  console.log('\n\n========== 3. FileChatMessageHistory ==========');
  console.log('Description: Persists chat history in JSON files\n');

  try {
    const chatHistoryDir = './chat_histories';

    // Create directory if it doesn't exist
    try {
      await fs.mkdir(chatHistoryDir, { recursive: true });
    } catch (err) {
      // Directory exists
    }

    // Custom file-based message history
    class FileChatMessageHistory extends ChatMessageHistory {
      constructor(sessionId, directory = './chat_histories') {
        super();
        this.sessionId = sessionId;
        this.filePath = `${directory}/${sessionId}.json`;
      }

      async getMessages() {
        try {
          const data = await fs.readFile(this.filePath, 'utf-8');
          const messages = JSON.parse(data);

          return messages.map(msg => {
            if (msg.type === 'human') {
              return new HumanMessage(msg.content);
            } else {
              return new AIMessage(msg.content);
            }
          });
        } catch (error) {
          // File doesn't exist yet
          return [];
        }
      }

      async addMessage(message) {
        const messages = await this.getMessages();
        messages.push({
          type: message._getType(),
          content: message.content,
          timestamp: new Date().toISOString(),
        });

        const serialized = messages.map(msg => ({
          type: msg.type || msg._getType(),
          content: msg.content,
          timestamp: msg.timestamp,
        }));

        await fs.writeFile(this.filePath, JSON.stringify(serialized, null, 2));
      }

      async clear() {
        try {
          await fs.unlink(this.filePath);
        } catch (error) {
          // File doesn't exist
        }
      }
    }

    // Use file-based memory
    const messageHistory = new FileChatMessageHistory('user-789', chatHistoryDir);
    const memory = new BufferMemory({
      chatHistory: messageHistory,
      returnMessages: true,
    });

    const chain = new ConversationChain({ llm, memory });

    // Have a conversation
    console.log('Starting conversation (saved to file)...\n');

    const response1 = await chain.call({
      input: 'My name is Bob and I love JavaScript.',
    });
    console.log('User: My name is Bob and I love JavaScript.');
    console.log('AI:', response1.response);

    const response2 = await chain.call({
      input: 'What is my name?',
    });
    console.log('\nUser: What is my name?');
    console.log('AI:', response2.response);

    // Show file contents
    const fileContents = await fs.readFile(`${chatHistoryDir}/user-789.json`, 'utf-8');
    console.log('\n--- File Contents (user-789.json) ---');
    console.log(fileContents);

    console.log(`\n✅ Chat history saved to: ${chatHistoryDir}/user-789.json`);

  } catch (error) {
    console.error('Error:', error.message);
  }
}

/**
 * 4. MongoDBChatMessageHistory
 * Stores chat history in MongoDB
 * Best for: Applications using MongoDB as primary database
 */
async function demonstrateMongoDBMemory() {
  console.log('\n\n========== 4. MongoDBChatMessageHistory ==========');
  console.log('Description: Persists chat history in MongoDB\n');

  console.log('MongoDB Configuration:');
  console.log(`URI: ${process.env.MONGODB_URI || 'mongodb://localhost:27017'}`);
  console.log(`Database: ${process.env.MONGODB_DATABASE || 'langchain_memory'}`);
  console.log('\n⚠️  Requires MongoDB server running');
  console.log('Start MongoDB: docker run -d -p 27017:27017 mongo:latest\n');

  const exampleCode = `
// With MongoDB running:
import { MongoDBChatMessageHistory } from '@langchain/mongodb';
import { BufferMemory } from 'langchain/memory';
import { MongoClient } from 'mongodb';

const client = new MongoClient(process.env.MONGODB_URI);
await client.connect();

const messageHistory = new MongoDBChatMessageHistory({
  collection: client.db('langchain').collection('chat_history'),
  sessionId: 'user-session-123',
});

const memory = new BufferMemory({
  chatHistory: messageHistory,
  returnMessages: true,
});

// Save context
await memory.saveContext(
  { input: 'Hello MongoDB!' },
  { output: 'Hi! Your messages are saved to MongoDB.' }
);

// Query with MongoDB's powerful aggregation
const sessions = await collection.aggregate([
  { $group: { _id: '$sessionId', count: { $sum: 1 } } }
]).toArray();
`;

  console.log('Example Code:', exampleCode);
  console.log('Use case: Document-based storage, flexible schema');
  console.log('Benefits: Scalable, rich queries, geographically distributed');
}

/**
 * 5. ZepMemory
 * Uses Zep for long-term memory management with automatic summarization
 * Best for: Production applications needing sophisticated memory
 */
async function demonstrateZepMemory() {
  console.log('\n\n========== 5. ZepMemory ==========');
  console.log('Description: Long-term memory with automatic summarization\n');

  console.log('Zep Configuration:');
  console.log(`API URL: ${process.env.ZEP_API_URL || 'http://localhost:8000'}`);
  console.log('\n⚠️  Requires Zep server running');
  console.log('Start Zep: docker run -d -p 8000:8000 ghcr.io/getzep/zep:latest\n');

  const exampleCode = `
// With Zep running:
import { ZepMemory } from '@langchain/community/memory/zep';
import { ConversationChain } from 'langchain/chains';

const memory = new ZepMemory({
  sessionId: 'user-session-999',
  baseURL: process.env.ZEP_API_URL,
  apiKey: process.env.ZEP_API_KEY,
  memoryKey: 'history',
});

const chain = new ConversationChain({ llm, memory });

// Zep automatically:
// - Extracts entities
// - Summarizes conversations
// - Enriches memory with metadata
// - Provides semantic search over history

await chain.call({ input: 'My name is Alice' });

// Zep enriches this with:
// - Entity extraction: { name: 'Alice', type: 'person' }
// - Fact extraction
// - Session summarization
`;

  console.log('Example Code:', exampleCode);
  console.log('\nKey Features:');
  console.log('- Automatic conversation summarization');
  console.log('- Entity extraction and tracking');
  console.log('- Fact extraction from conversations');
  console.log('- Vector search over conversation history');
  console.log('- Session management and metadata');

  console.log('\nUse case: Production chatbots, customer service, complex conversations');
}

/**
 * Main execution function
 */
async function main() {
  console.log('🧠 LangChain External Storage Memory Types');
  console.log('==========================================');

  try {
    await demonstrateRedisMemory();
    await demonstrateSQLMemory();
    await demonstrateFileMemory();
    await demonstrateMongoDBMemory();
    await demonstrateZepMemory();

    console.log('\n\n✅ All external storage memory demonstrations completed!');
    console.log('\n📝 Note: Some examples require external services (Redis, MongoDB, Zep)');
    console.log('   See the code comments for setup instructions.');

  } catch (error) {
    console.error('❌ Error:', error.message);
    console.error('Stack:', error.stack);
  }
}

// Run the demonstrations
main();
