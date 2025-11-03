# 🧠 LangChain Memory Types - Complete Guide

A comprehensive, hands-on guide to **20+ memory types** in LangChain, featuring working examples, production patterns, and best practices.

## 📋 Table of Contents

- [Overview](#overview)
- [Memory Types Covered](#memory-types-covered)
- [Quick Start](#quick-start)
- [Installation](#installation)
- [Memory Categories](#memory-categories)
- [Usage Examples](#usage-examples)
- [Configuration](#configuration)
- [Best Practices](#best-practices)
- [Troubleshooting](#troubleshooting)

## 🎯 Overview

This repository provides **production-ready examples** of every major memory type in LangChain. Each example is fully documented, runnable, and demonstrates real-world use cases.

### What You'll Learn

- ✅ How to implement 20+ different memory types
- ✅ When to use each memory type
- ✅ How to persist conversations across sessions
- ✅ How to combine multiple memory types
- ✅ Production deployment patterns
- ✅ Performance optimization techniques

## 📚 Memory Types Covered

### Basic Memory (4 types)
1. **ConversationBufferMemory** - Stores entire conversation history
2. **ConversationBufferWindowMemory** - Keeps last K interactions
3. **ConversationSummaryMemory** - Summarizes conversation to save tokens
4. **ConversationTokenBufferMemory** - Maintains token limit

### Advanced Memory (4 types)
5. **ConversationKGMemory** - Knowledge graph extraction
6. **VectorStoreRetrieverMemory** - Semantic similarity search
7. **CombinedMemory** - Multiple memory types together
8. **EntityMemory** - Track specific entities

### External Storage (5 types)
9. **RedisChatMessageHistory** - Redis persistence
10. **SQLChatMessageHistory** - SQL database storage
11. **FileChatMessageHistory** - Local file storage
12. **MongoDBChatMessageHistory** - MongoDB storage
13. **ZepMemory** - Zep long-term memory service

### Cloud Storage (3 types)
14. **PostgresChatMessageHistory** - PostgreSQL database
15. **DynamoDBChatMessageHistory** - AWS DynamoDB
16. **AstraDBChatMessageHistory** - DataStax Astra DB

### Conceptual Memory (4 types)
17. **EphemeralMemory** - Temporary session memory
18. **SemanticMemory** - Knowledge and facts
19. **EpisodicMemory** - Events and experiences
20. **ProceduralMemory** - Skills and procedures

## 🚀 Quick Start

```bash
# 1. Clone the repository
git clone <your-repo-url>
cd MemoryTypesLangChain

# 2. Install dependencies
npm install

# 3. Configure environment
cp .env.example .env
# Edit .env and add your OPENAI_API_KEY

# 4. Run examples
npm run basic        # Basic memory types
npm run advanced     # Advanced memory types
npm run external     # External storage
npm run cloud        # Cloud storage
npm run conceptual   # Conceptual memory types
npm run all          # Run all examples
```

## 📦 Installation

### Prerequisites

- Node.js 18+ or higher
- npm or yarn
- OpenAI API key (required)
- Optional: Redis, MongoDB, PostgreSQL (for specific examples)

### Install Dependencies

```bash
npm install
```

### Core Dependencies

```json
{
  "@langchain/openai": "^0.3.0",
  "@langchain/community": "^0.3.0",
  "langchain": "^0.3.0",
  "dotenv": "^16.4.5"
}
```

### Optional Dependencies (for specific memory types)

```bash
# For Redis
npm install redis ioredis

# For SQL databases
npm install better-sqlite3 pg

# For MongoDB
npm install mongodb

# For AWS DynamoDB
npm install @aws-sdk/client-dynamodb

# For Astra DB
npm install @datastax/astra-db-ts

# For Zep
npm install zep-cloud
```

## 🗂️ Memory Categories

### 1. Basic Memory Types

**When to use:** Simple applications, prototyping, learning

```javascript
import { BufferMemory } from 'langchain/memory';

const memory = new BufferMemory({
  returnMessages: true,
  memoryKey: 'history',
});
```

**Features:**
- Easy to implement
- No external dependencies
- Good for development and testing
- Limited scalability

### 2. Advanced Memory Types

**When to use:** Complex conversations, semantic search needs

```javascript
import { VectorStoreRetrieverMemory } from 'langchain/memory';
import { MemoryVectorStore } from 'langchain/vectorstores/memory';

const vectorStore = new MemoryVectorStore(embeddings);
const memory = new VectorStoreRetrieverMemory({
  vectorStoreRetriever: vectorStore.asRetriever(3),
  memoryKey: 'history',
});
```

**Features:**
- Semantic search capabilities
- Handles large conversation histories
- Intelligent context retrieval
- Requires embeddings model

### 3. External Storage Memory

**When to use:** Production applications, persistence required

```javascript
import { RedisChatMessageHistory } from '@langchain/redis';

const messageHistory = new RedisChatMessageHistory({
  sessionId: 'user-123',
  config: { url: 'redis://localhost:6379' }
});
```

**Features:**
- Persistent across restarts
- Distributed system support
- Scalable storage
- Requires external service

### 4. Cloud Storage Memory

**When to use:** Enterprise applications, global scale

```javascript
import { PostgresChatMessageHistory } from '@langchain/community/stores/message/postgres';

const messageHistory = new PostgresChatMessageHistory({
  tableName: 'message_store',
  sessionId: 'user-123',
  pool: postgresPool,
});
```

**Features:**
- Highly scalable
- Enterprise-grade reliability
- Built-in backup and recovery
- Cloud-native integration

## 💻 Usage Examples

### Example 1: Simple Chat with Memory

```javascript
import { ChatOpenAI } from '@langchain/openai';
import { ConversationChain } from 'langchain/chains';
import { BufferMemory } from 'langchain/memory';

const llm = new ChatOpenAI({ temperature: 0.7 });
const memory = new BufferMemory({ returnMessages: true });
const chain = new ConversationChain({ llm, memory });

// Conversation
await chain.call({ input: 'Hi! My name is Alice.' });
await chain.call({ input: 'What is my name?' });
// AI will remember: "Your name is Alice."
```

### Example 2: Persistent Chat with Redis

```javascript
import { RedisChatMessageHistory } from '@langchain/redis';
import { BufferMemory } from 'langchain/memory';

const messageHistory = new RedisChatMessageHistory({
  sessionId: 'user-123',
  config: { url: process.env.REDIS_URL }
});

const memory = new BufferMemory({
  chatHistory: messageHistory,
  returnMessages: true,
});

// Conversation persists across app restarts
```

### Example 3: Semantic Memory Search

```javascript
import { VectorStoreRetrieverMemory } from 'langchain/memory';
import { MemoryVectorStore } from 'langchain/vectorstores/memory';
import { OpenAIEmbeddings } from '@langchain/openai';

const embeddings = new OpenAIEmbeddings();
const vectorStore = new MemoryVectorStore(embeddings);

const memory = new VectorStoreRetrieverMemory({
  vectorStoreRetriever: vectorStore.asRetriever(3),
  memoryKey: 'history',
});

// Retrieves semantically similar past conversations
```

### Example 4: Combined Memory (Short + Long Term)

```javascript
import { CombinedMemory, BufferMemory } from 'langchain/memory';
import { VectorStoreRetrieverMemory } from 'langchain/memory';

const shortTerm = new BufferMemory({ memoryKey: 'chat_history' });
const longTerm = new VectorStoreRetrieverMemory({
  vectorStoreRetriever: vectorStore.asRetriever(2),
  memoryKey: 'long_term',
});

const combinedMemory = new CombinedMemory({
  memories: [shortTerm, longTerm],
});

// Uses both short-term buffer and long-term semantic search
```

## ⚙️ Configuration

### Environment Variables

Create a `.env` file in the root directory:

```env
# Required
OPENAI_API_KEY=sk-your-api-key-here

# Optional - Redis
REDIS_URL=redis://localhost:6379

# Optional - MongoDB
MONGODB_URI=mongodb://localhost:27017
MONGODB_DATABASE=langchain_memory

# Optional - PostgreSQL
POSTGRES_URL=postgresql://user:password@localhost:5432/db

# Optional - DynamoDB
AWS_ACCESS_KEY_ID=your-access-key
AWS_SECRET_ACCESS_KEY=your-secret-key
AWS_REGION=us-east-1

# Optional - Astra DB
ASTRA_DB_APPLICATION_TOKEN=your-token
ASTRA_DB_API_ENDPOINT=your-endpoint

# Optional - Zep
ZEP_API_URL=http://localhost:8000
ZEP_API_KEY=your-zep-api-key
```

### External Services Setup

#### Redis (Docker)

```bash
docker run -d -p 6379:6379 redis:latest
```

#### MongoDB (Docker)

```bash
docker run -d -p 27017:27017 mongo:latest
```

#### PostgreSQL (Docker)

```bash
docker run -d -p 5432:5432 \
  -e POSTGRES_PASSWORD=mypassword \
  postgres:latest
```

#### Zep (Docker)

```bash
docker run -d -p 8000:8000 ghcr.io/getzep/zep:latest
```

## 🎯 Best Practices

### 1. Choose the Right Memory Type

```
┌─────────────────────┬────────────────────┬───────────────┐
│ Use Case            │ Recommended Memory │ Reason        │
├─────────────────────┼────────────────────┼───────────────┤
│ Simple chatbot      │ BufferMemory       │ Easy, fast    │
│ Long conversations  │ WindowMemory       │ Cost-effective│
│ Cost optimization   │ SummaryMemory      │ Saves tokens  │
│ Semantic search     │ VectorMemory       │ Smart recall  │
│ Production app      │ Redis/SQL/Postgres │ Persistent    │
│ Global scale        │ DynamoDB/AstraDB   │ Scalable      │
│ Privacy-sensitive   │ EphemeralMemory    │ Auto-expires  │
└─────────────────────┴────────────────────┴───────────────┘
```

### 2. Memory Management

- **Clear memory periodically** to prevent token overflow
- **Use window memory** for long-running conversations
- **Implement session timeouts** for inactive users
- **Monitor memory size** in production

```javascript
// Clear memory when needed
await memory.clear();

// Check memory size (for buffer memory)
const variables = await memory.loadMemoryVariables({});
console.log('Messages in memory:', variables.history.length);
```

### 3. Performance Optimization

```javascript
// Use window memory to limit context
const memory = new BufferWindowMemory({ k: 5 });

// Use token buffer to control costs
const memory = new ConversationTokenBufferMemory({
  llm,
  maxTokenLimit: 500,
});

// Use summary for very long conversations
const memory = new ConversationSummaryMemory({ llm });
```

### 4. Error Handling

```javascript
try {
  await memory.saveContext({ input }, { output });
} catch (error) {
  console.error('Failed to save to memory:', error);
  // Implement fallback strategy
}
```

### 5. Testing

```javascript
// Always test memory behavior
const testMemory = async () => {
  const memory = new BufferMemory();

  await memory.saveContext(
    { input: 'Test message' },
    { output: 'Test response' }
  );

  const vars = await memory.loadMemoryVariables({});
  assert(vars.history.length === 2); // Human + AI message
};
```

## 🐛 Troubleshooting

### Common Issues

#### 1. "Memory is too long" Error

**Problem:** Conversation exceeds token limit

**Solution:**
```javascript
// Use window or token buffer memory
const memory = new BufferWindowMemory({ k: 10 });
// or
const memory = new ConversationTokenBufferMemory({
  llm,
  maxTokenLimit: 2000,
});
```

#### 2. Redis Connection Failed

**Problem:** Cannot connect to Redis

**Solution:**
```bash
# Check if Redis is running
docker ps | grep redis

# Start Redis
docker run -d -p 6379:6379 redis:latest

# Test connection
redis-cli ping
```

#### 3. High Costs / Token Usage

**Problem:** Memory consuming too many tokens

**Solution:**
```javascript
// Use summary memory
const memory = new ConversationSummaryMemory({ llm });

// Or limit token buffer
const memory = new ConversationTokenBufferMemory({
  llm,
  maxTokenLimit: 500, // Adjust as needed
});
```

#### 4. Memory Not Persisting

**Problem:** Messages lost after restart

**Solution:**
```javascript
// Use external storage
import { FileChatMessageHistory } from './custom/file-history';

const messageHistory = new FileChatMessageHistory({
  sessionId: 'user-123',
  directory: './chat_histories',
});

const memory = new BufferMemory({
  chatHistory: messageHistory,
});
```

## 📊 Performance Comparison

```
Memory Type              | Speed | Cost | Persistence | Best For
─────────────────────────┼───────┼──────┼─────────────┼─────────────────
BufferMemory             | ⚡⚡⚡  | 💰   | ❌          | Development
WindowMemory             | ⚡⚡⚡  | 💰💰 | ❌          | Long chats
SummaryMemory            | ⚡⚡   | 💰💰💰| ❌          | Cost savings
TokenBufferMemory        | ⚡⚡⚡  | 💰💰 | ❌          | Token control
VectorMemory             | ⚡⚡   | 💰💰💰| ✅*         | Semantic search
RedisMemory              | ⚡⚡⚡  | 💰💰 | ✅          | Distributed apps
SQLMemory                | ⚡⚡   | 💰💰 | ✅          | Analytics
PostgresMemory           | ⚡⚡   | 💰💰 | ✅          | Enterprise
DynamoDBMemory           | ⚡⚡⚡  | 💰💰💰| ✅          | AWS serverless
AstraDBMemory            | ⚡⚡⚡  | 💰💰 | ✅          | Global scale

* Requires vector database configuration
```

## 🔗 Additional Resources

- [LangChain Documentation](https://js.langchain.com/docs/)
- [LangChain Memory Guide](https://js.langchain.com/docs/modules/memory/)
- [OpenAI API Documentation](https://platform.openai.com/docs)
- [Redis Documentation](https://redis.io/docs/)
- [MongoDB Documentation](https://docs.mongodb.com/)
- [PostgreSQL Documentation](https://www.postgresql.org/docs/)

## 📝 File Structure

```
MemoryTypesLangChain/
├── examples/
│   ├── 01-basic-memories.js          # Buffer, Window, Summary, Token
│   ├── 02-advanced-memories.js       # KG, Vector, Combined, Entity
│   ├── 03-external-storage.js        # Redis, SQL, File, MongoDB, Zep
│   ├── 04-cloud-storage.js           # Postgres, DynamoDB, AstraDB
│   └── 05-conceptual-memories.js     # Ephemeral, Semantic, Episodic, Procedural
├── package.json                      # Dependencies and scripts
├── .env.example                      # Environment template
└── README.md                         # This file
```

## 🤝 Contributing

Contributions are welcome! Feel free to:

- Report bugs
- Suggest new memory implementations
- Improve documentation
- Add more examples

## 📄 License

ISC

## 🎓 Learning Path

### Beginner
1. Start with `01-basic-memories.js`
2. Understand Buffer, Window, and Summary memory
3. Run simple examples

### Intermediate
1. Explore `02-advanced-memories.js`
2. Learn Vector and Combined memory
3. Implement Entity tracking

### Advanced
1. Study `03-external-storage.js` and `04-cloud-storage.js`
2. Set up Redis, MongoDB, or PostgreSQL
3. Deploy to production

### Expert
1. Explore `05-conceptual-memories.js`
2. Build custom memory types
3. Combine multiple memory systems

## 🚀 Next Steps

1. ✅ Install dependencies: `npm install`
2. ✅ Configure `.env` file with your API key
3. ✅ Run basic examples: `npm run basic`
4. ✅ Experiment with different memory types
5. ✅ Build your own chatbot with memory!

---

**Happy coding! 🧠💡**

For questions or issues, please check the troubleshooting section or open an issue on GitHub.
