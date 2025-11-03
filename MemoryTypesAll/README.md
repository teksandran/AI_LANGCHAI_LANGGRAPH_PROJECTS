# 🧠 LangChain Memory Types - Complete Collection

A comprehensive, hands-on implementation of **20 different memory types** for LangChain applications. Each memory type is fully documented with working examples, use cases, and best practices.

## 📋 Table of Contents

- [Overview](#overview)
- [Memory Types](#memory-types)
- [Installation](#installation)
- [Quick Start](#quick-start)
- [Detailed Usage](#detailed-usage)
- [Architecture](#architecture)
- [Contributing](#contributing)

## 🎯 Overview

This repository provides production-ready implementations of various memory strategies for building sophisticated LLM applications with LangChain. From simple buffer memories to complex cognitive-inspired systems, each implementation is:

- ✅ **Fully Working** - Ready to run with minimal setup
- 📚 **Well Documented** - Clear explanations and use cases
- 🔧 **Practical** - Real-world examples and patterns
- 🧪 **Tested** - Demonstrates actual functionality

## 🗂️ Memory Types

### Basic Memory (In-Memory)

1. **[ConversationBufferMemory](01_ConversationBufferMemory.py)**
   - Stores full conversation history
   - Best for: Short conversations, debugging
   - Limitation: Unbounded memory growth

2. **[ConversationBufferWindowMemory](02_ConversationBufferWindowMemory.py)**
   - Keeps only last K interactions
   - Best for: Long conversations, recent context focus
   - Limitation: Forgets older context

3. **[ConversationTokenBufferMemory](03_ConversationTokenBufferMemory.py)**
   - Manages conversation within token limits
   - Best for: API cost management, preventing token errors
   - Limitation: Requires LLM for token counting

4. **[ConversationSummaryMemory](04_ConversationSummaryMemory.py)**
   - Creates progressive summaries
   - Best for: Long conversations, efficient context
   - Limitation: May lose specific details

5. **[ConversationSummaryBufferMemory](05_ConversationSummaryBufferMemory.py)**
   - Combines summary and buffer approaches
   - Best for: Balance between detail and efficiency
   - Limitation: More complex implementation

### Advanced Memory (Vector/Entity)

6. **[VectorStoreRetrieverMemory](06_VectorStoreRetrieverMemory.py)**
   - Semantic search over past conversations
   - Best for: Finding related discussions, large histories
   - Limitation: Requires vector store setup

7. **[EntityMemory](07_EntityMemory.py)**
   - Tracks entities (people, places, things)
   - Best for: Personalization, entity relationships
   - Limitation: Requires entity extraction

### Composite Memory

8. **[CombinedMemory](08_CombinedMemory.py)**
   - Combines multiple memory types
   - Best for: Complex applications, comprehensive context
   - Limitation: Increased complexity and costs

9. **[ReadOnlySharedMemory](09_ReadOnlySharedMemory.py)**
   - Read-only shared memory for multi-agent systems
   - Best for: Multiple agents, preventing corruption
   - Limitation: Cannot write directly

### Workflow Memory

10. **[SequentialMemory](10_SequentialMemory.py)**
    - Tracks sequential workflow steps
    - Best for: Pipelines, ETL, staged processing
    - Limitation: Linear flow only

### Persistent Storage

11. **[FileChatMessageHistory](11_FileChatMessageHistory.py)**
    - Persists to JSON files
    - Best for: Local persistence, development
    - Requirement: Local file system

12. **[RedisChatMessageHistory](12_RedisChatMessageHistory.py)**
    - High-performance Redis storage
    - Best for: Distributed systems, high throughput
    - Requirement: Redis server

13. **[PostgresChatMessageHistory](13_PostgresChatMessageHistory.py)**
    - Relational database persistence
    - Best for: Enterprise apps, complex queries
    - Requirement: PostgreSQL server

14. **[DynamoDBChatMessageHistory](14_DynamoDBChatMessageHistory.py)**
    - Serverless AWS DynamoDB storage
    - Best for: Serverless apps, global distribution
    - Requirement: AWS credentials

### Custom Advanced Memory

15. **[WindowMemory](15_16_17_WindowCheckpointLongTerm.py)**
    - Advanced windowing with overlap
    - Best for: Context continuity, sliding windows

16. **[CheckpointMemory](15_16_17_WindowCheckpointLongTerm.py)**
    - Save and restore memory states
    - Best for: State management, experimentation

17. **[LongTermMemory](15_16_17_WindowCheckpointLongTerm.py)**
    - Persistent long-term semantic storage
    - Best for: Historical context, semantic search

### Cognitive-Inspired Memory

18. **[EpisodicMemory](18_19_20_EpisodicSemanticProcedural.py)**
    - Time-stamped experiences and events
    - Inspired by: Human autobiographical memory
    - Stores: "I remember when..."

19. **[SemanticMemory](18_19_20_EpisodicSemanticProcedural.py)**
    - Facts and knowledge without temporal context
    - Inspired by: Human general knowledge
    - Stores: "I know that..."

20. **[ProceduralMemory](18_19_20_EpisodicSemanticProcedural.py)**
    - How-to knowledge and learned skills
    - Inspired by: Human skill memory
    - Stores: "I know how to..."

## 🚀 Installation

### Prerequisites

- Python 3.8+
- OpenAI API key (for most demos)
- Optional: Redis, PostgreSQL, AWS credentials (for specific demos)

### Setup

```bash
# Clone the repository
cd MemoryTypesAll

# Install dependencies
pip install -r requirements.txt

# Create .env file
cat > .env << EOF
OPENAI_API_KEY=your_openai_api_key_here
# Optional for specific demos:
# REDIS_URL=redis://localhost:6379/0
# POSTGRES_CONNECTION_STRING=postgresql://user:pass@localhost:5432/db
# AWS credentials for DynamoDB
EOF
```

### Optional Services

**For Redis (Demo 12):**
```bash
docker run -d -p 6379:6379 redis
```

**For PostgreSQL (Demo 13):**
```bash
docker run -d -p 5432:5432 -e POSTGRES_PASSWORD=password -e POSTGRES_DB=chathistory postgres
```

## 🎮 Quick Start

### Run Interactive Demo

```bash
python main_demo.py
```

This launches an interactive menu where you can:
- Run individual demos by number
- View demos by category
- See detailed requirements
- Run all demos sequentially

### Run Individual Demo

```bash
# Example: Run ConversationBufferMemory demo
python 01_ConversationBufferMemory.py

# Example: Run EntityMemory demo
python 07_EntityMemory.py
```

### Run by Category

```bash
# Basic memory types (1-5)
python 01_ConversationBufferMemory.py
python 02_ConversationBufferWindowMemory.py
# ... etc

# Persistent storage (11-14)
python 11_FileChatMessageHistory.py
python 12_RedisChatMessageHistory.py
# ... etc

# Cognitive memory (18-20)
python 18_19_20_EpisodicSemanticProcedural.py
```

## 📖 Detailed Usage

### Example: Basic Usage

```python
from langchain.memory import ConversationBufferMemory
from langchain.chains import ConversationChain
from langchain_openai import ChatOpenAI

# Create memory
memory = ConversationBufferMemory()

# Create conversation chain
llm = ChatOpenAI(temperature=0.7)
conversation = ConversationChain(llm=llm, memory=memory)

# Have a conversation
response1 = conversation.predict(input="Hi, I'm Alice")
response2 = conversation.predict(input="What's my name?")
# AI remembers: "Your name is Alice"
```

### Example: Combined Memory

```python
from langchain.memory import (
    CombinedMemory,
    ConversationBufferMemory,
    ConversationEntityMemory
)

# Combine multiple memories
buffer_mem = ConversationBufferMemory(memory_key="chat_history")
entity_mem = ConversationEntityMemory(llm=llm, memory_key="entities")

combined = CombinedMemory(memories=[buffer_mem, entity_mem])

# Use in chain
conversation = ConversationChain(llm=llm, memory=combined)
```

### Example: Persistent Storage

```python
from langchain.memory import ConversationBufferMemory
from langchain.memory import FileChatMessageHistory

# File-based persistence
file_history = FileChatMessageHistory("./session_123.json")
memory = ConversationBufferMemory(chat_memory=file_history)

# Conversation persists across restarts
conversation = ConversationChain(llm=llm, memory=memory)
```

## 🏗️ Architecture

### Memory Hierarchy

```
Memory Types
│
├── In-Memory (1-5, 15-17)
│   ├── Buffer-based: Full/Window/Token
│   ├── Summary-based: Summary/SummaryBuffer
│   └── Custom: Window/Checkpoint/LongTerm
│
├── Semantic (6, 7)
│   ├── Vector Store (similarity search)
│   └── Entity Tracking (knowledge graphs)
│
├── Composite (8, 9, 10)
│   ├── Combined (multiple strategies)
│   ├── Shared (multi-agent)
│   └── Sequential (workflow)
│
├── Persistent (11-14)
│   ├── File System
│   ├── Cache (Redis)
│   ├── Database (PostgreSQL)
│   └── Cloud (DynamoDB)
│
└── Cognitive (18-20)
    ├── Episodic (autobiographical)
    ├── Semantic (factual)
    └── Procedural (skills)
```

### Decision Matrix

| Use Case | Recommended Memory | Why |
|----------|-------------------|-----|
| Chatbot (short sessions) | ConversationBufferMemory | Simple, full context |
| Chatbot (long sessions) | ConversationSummaryBufferMemory | Efficient, maintains detail |
| Multi-user web app | RedisChatMessageHistory | Fast, distributed |
| Enterprise application | PostgresChatMessageHistory | ACID, complex queries |
| Serverless app | DynamoDBChatMessageHistory | Scalable, pay-per-use |
| Research/prototyping | FileChatMessageHistory | Simple, no setup |
| Multi-agent system | ReadOnlySharedMemory | Safe shared access |
| ETL/Pipeline | SequentialMemory | Workflow tracking |
| Personal assistant | EntityMemory + EpisodicMemory | Personalized context |

## 🧪 Testing

Each demo file can be run independently:

```bash
# Test basic memory
python 01_ConversationBufferMemory.py

# Test with external service (requires Redis)
python 12_RedisChatMessageHistory.py

# Test cognitive memories
python 18_19_20_EpisodicSemanticProcedural.py
```

## 🐛 Troubleshooting

### Common Issues

**OpenAI API Error:**
```bash
# Make sure .env file has valid API key
OPENAI_API_KEY=sk-...
```

**Redis Connection Error:**
```bash
# Start Redis
docker run -d -p 6379:6379 redis
```

**PostgreSQL Connection Error:**
```bash
# Start PostgreSQL
docker run -d -p 5432:5432 -e POSTGRES_PASSWORD=password postgres
```

**Import Error:**
```bash
# Install missing packages
pip install -r requirements.txt
```

## 📚 Resources

- [LangChain Documentation](https://python.langchain.com/docs/modules/memory/)
- [OpenAI API](https://platform.openai.com/docs/api-reference)
- [Redis Documentation](https://redis.io/docs/)
- [PostgreSQL Documentation](https://www.postgresql.org/docs/)

## 🤝 Contributing

Contributions are welcome! Please feel free to:
- Add new memory types
- Improve existing implementations
- Add more examples
- Fix bugs
- Improve documentation

## 📝 License

This project is provided as educational material for learning LangChain memory patterns.

## 🙏 Acknowledgments

- Built with [LangChain](https://langchain.com/)
- Inspired by cognitive science and human memory systems
- Community feedback and contributions

---

**Happy Building! 🚀**

For questions or issues, please check the individual demo files for detailed documentation and examples.
