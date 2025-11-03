# 🧠 LangChain Memory Types - Complete Python Guide

A comprehensive, hands-on guide to **20+ memory types** in LangChain for Python, featuring working examples, production patterns, and best practices.

## 📋 Table of Contents

- [Overview](#overview)
- [Memory Types Covered](#memory-types-covered)
- [Quick Start](#quick-start)
- [Installation](#installation)
- [Usage Examples](#usage-examples)
- [Running Examples](#running-examples)
- [Best Practices](#best-practices)
- [Troubleshooting](#troubleshooting)

## 🎯 Overview

This repository provides **production-ready Python examples** of every major memory type in LangChain. Each example is fully documented, runnable, and demonstrates real-world use cases.

### What You'll Learn

- ✅ How to implement 20+ different memory types in Python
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
8. **ConversationEntityMemory** - Track specific entities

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
17. **EphemeralMemory** - Auto-expiring temporary memory
18. **SemanticMemory** - Knowledge and facts storage
19. **EpisodicMemory** - Events and experiences with context
20. **ProceduralMemory** - Skills and procedures

## 🚀 Quick Start

```bash
# 1. Create virtual environment
python -m venv venv

# Activate on Windows
venv\Scripts\activate

# Activate on Mac/Linux
source venv/bin/activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Configure environment
cp .env.example .env
# Edit .env and add your OPENAI_API_KEY

# 4. Run examples
python python_examples/01_basic_memories.py
python python_examples/02_advanced_memories.py
python python_examples/03_external_storage.py
python python_examples/04_cloud_storage.py
python python_examples/05_conceptual_memories.py
```

## 📦 Installation

### Prerequisites

- Python 3.8 or higher
- pip
- OpenAI API key (required)
- Optional: Redis, MongoDB, PostgreSQL (for specific examples)

### Install Dependencies

```bash
# Create and activate virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install all dependencies
pip install -r requirements.txt
```

### Core Dependencies

```
langchain==0.3.0
langchain-community==0.3.0
langchain-openai==0.2.0
openai==1.51.0
python-dotenv==1.0.1
faiss-cpu==1.8.0
```

### Optional Dependencies (for specific memory types)

```bash
# For Redis
pip install redis

# For MongoDB
pip install pymongo

# For PostgreSQL
pip install psycopg2-binary

# For AWS DynamoDB
pip install boto3

# For Astra DB
pip install astrapy

# For Zep
pip install zep-python
```

## 💻 Usage Examples

### Example 1: Simple Chat with Memory

```python
from langchain_openai import ChatOpenAI
from langchain.chains import ConversationChain
from langchain.memory import ConversationBufferMemory

llm = ChatOpenAI(temperature=0.7)
memory = ConversationBufferMemory(return_messages=True)
chain = ConversationChain(llm=llm, memory=memory)

# Conversation
chain.predict(input="Hi! My name is Alice.")
response = chain.predict(input="What is my name?")
print(response)  # AI will remember: "Your name is Alice."
```

### Example 2: Persistent Chat with Redis

```python
from langchain_community.chat_message_histories import RedisChatMessageHistory
from langchain.memory import ConversationBufferMemory
from langchain.chains import ConversationChain

message_history = RedisChatMessageHistory(
    session_id="user-123",
    url="redis://localhost:6379"
)

memory = ConversationBufferMemory(
    chat_memory=message_history,
    return_messages=True
)

chain = ConversationChain(llm=llm, memory=memory)
# Conversation persists across app restarts
```

### Example 3: Semantic Memory Search

```python
from langchain.memory import VectorStoreRetrieverMemory
from langchain.vectorstores import FAISS
from langchain_openai import OpenAIEmbeddings

embeddings = OpenAIEmbeddings()
vectorstore = FAISS.from_texts(
    ["Initial text"],
    embeddings
)

memory = VectorStoreRetrieverMemory(
    retriever=vectorstore.as_retriever(search_kwargs={"k": 3}),
    memory_key="history"
)

# Retrieves semantically similar past conversations
memory.save_context(
    {"input": "I love Python programming"},
    {"output": "Python is great!"}
)
```

### Example 4: Combined Memory (Short + Long Term)

```python
from langchain.memory import CombinedMemory, ConversationBufferMemory
from langchain.memory import VectorStoreRetrieverMemory

short_term = ConversationBufferMemory(
    memory_key="chat_history",
    return_messages=True
)

long_term = VectorStoreRetrieverMemory(
    retriever=vectorstore.as_retriever(search_kwargs={"k": 2}),
    memory_key="long_term"
)

combined_memory = CombinedMemory(
    memories=[short_term, long_term]
)

# Uses both short-term buffer and long-term semantic search
```

## 🎮 Running Examples

### Run Basic Memory Examples

```bash
python python_examples/01_basic_memories.py
```

Output:
```
🧠 LangChain Basic Memory Types Demonstration (Python)
============================================================

========== 1. ConversationBufferMemory ==========
Description: Stores the entire conversation history
...
```

### Run Advanced Memory Examples

```bash
python python_examples/02_advanced_memories.py
```

### Run External Storage Examples

```bash
# Start required services first
docker-compose up -d redis mongodb postgres

# Run examples
python python_examples/03_external_storage.py
```

### Run Cloud Storage Examples

```bash
python python_examples/04_cloud_storage.py
```

### Run Conceptual Memory Examples

```bash
python python_examples/05_conceptual_memories.py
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
POSTGRES_URL=postgresql://langchain:langchain_password@localhost:5432/langchain_db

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
  -e POSTGRES_USER=langchain \
  -e POSTGRES_PASSWORD=langchain_password \
  -e POSTGRES_DB=langchain_db \
  postgres:latest
```

#### All Services at Once

```bash
# Use docker-compose
docker-compose up -d

# Check status
docker-compose ps

# Stop services
docker-compose down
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

```python
# Clear memory when needed
memory.clear()

# Check memory size
variables = memory.load_memory_variables({})
print(f"Messages in memory: {len(variables['history'])}")

# Use window memory to limit context
from langchain.memory import ConversationBufferWindowMemory
memory = ConversationBufferWindowMemory(k=5)
```

### 3. Error Handling

```python
try:
    memory.save_context(
        {"input": user_input},
        {"output": ai_output}
    )
except Exception as e:
    print(f"Failed to save to memory: {e}")
    # Implement fallback strategy
```

### 4. Performance Optimization

```python
# Use token buffer to control costs
from langchain.memory import ConversationTokenBufferMemory

memory = ConversationTokenBufferMemory(
    llm=llm,
    max_token_limit=500
)

# Use summary for very long conversations
from langchain.memory import ConversationSummaryMemory

memory = ConversationSummaryMemory(llm=llm)
```

## 🐛 Troubleshooting

### Common Issues

#### 1. "Memory is too long" Error

**Problem:** Conversation exceeds token limit

**Solution:**
```python
# Use window memory
from langchain.memory import ConversationBufferWindowMemory
memory = ConversationBufferWindowMemory(k=10)

# Or use token buffer memory
from langchain.memory import ConversationTokenBufferMemory
memory = ConversationTokenBufferMemory(
    llm=llm,
    max_token_limit=2000
)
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

#### 3. Import Errors

**Problem:** ModuleNotFoundError

**Solution:**
```bash
# Make sure virtual environment is activated
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Reinstall dependencies
pip install -r requirements.txt

# For specific modules
pip install langchain-community
pip install faiss-cpu
```

#### 4. OpenAI API Errors

**Problem:** Authentication error or rate limit

**Solution:**
```python
# Check API key is set
import os
from dotenv import load_dotenv
load_dotenv()

api_key = os.getenv("OPENAI_API_KEY")
print(f"API Key configured: {bool(api_key)}")

# Add retry logic
from langchain_openai import ChatOpenAI
llm = ChatOpenAI(
    temperature=0.7,
    max_retries=3,
    request_timeout=30
)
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

## 📝 File Structure

```
MemoryTypesLangChain/
├── python_examples/
│   ├── 01_basic_memories.py          # Buffer, Window, Summary, Token
│   ├── 02_advanced_memories.py       # KG, Vector, Combined, Entity
│   ├── 03_external_storage.py        # Redis, SQL, File, MongoDB, Zep
│   ├── 04_cloud_storage.py           # Postgres, DynamoDB, AstraDB
│   └── 05_conceptual_memories.py     # Ephemeral, Semantic, Episodic, Procedural
├── requirements.txt                  # Python dependencies
├── .env.example                      # Environment template
├── docker-compose.yml                # Docker services
└── README_PYTHON.md                  # This file
```

## 🔗 Additional Resources

- [LangChain Python Documentation](https://python.langchain.com/)
- [LangChain Memory Guide](https://python.langchain.com/docs/modules/memory/)
- [OpenAI API Documentation](https://platform.openai.com/docs)
- [FAISS Documentation](https://github.com/facebookresearch/faiss)

## 🎓 Learning Path

### Beginner
1. Start with `01_basic_memories.py`
2. Understand Buffer, Window, and Summary memory
3. Run simple examples

### Intermediate
1. Explore `02_advanced_memories.py`
2. Learn Vector and Combined memory
3. Implement Entity tracking

### Advanced
1. Study `03_external_storage.py` and `04_cloud_storage.py`
2. Set up Redis, MongoDB, or PostgreSQL
3. Deploy to production

### Expert
1. Explore `05_conceptual_memories.py`
2. Build custom memory types
3. Combine multiple memory systems

## 🚀 Next Steps

1. ✅ Create virtual environment: `python -m venv venv`
2. ✅ Activate it: `source venv/bin/activate`
3. ✅ Install dependencies: `pip install -r requirements.txt`
4. ✅ Configure `.env` file with your API key
5. ✅ Run basic examples: `python python_examples/01_basic_memories.py`
6. ✅ Experiment with different memory types
7. ✅ Build your own chatbot with memory!

---

**Happy coding! 🧠💡**

For questions or issues, please check the troubleshooting section or create an issue on GitHub.
