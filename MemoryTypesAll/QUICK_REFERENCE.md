# 🚀 Quick Reference Guide

## One-Page Overview of All 20 Memory Types

### 📌 Quick Selection Guide

**"I need to..."** → **Use this memory type:**

| Need | Memory Type | File |
|------|------------|------|
| Simple chatbot | ConversationBufferMemory | `01_*.py` |
| Long conversations | ConversationSummaryBufferMemory | `05_*.py` |
| Save costs | ConversationBufferWindowMemory | `02_*.py` |
| Multi-user app | RedisChatMessageHistory | `12_*.py` |
| Remember people/places | EntityMemory | `07_*.py` |
| Find related topics | VectorStoreRetrieverMemory | `06_*.py` |
| Multi-agent system | CombinedMemory + ReadOnlySharedMemory | `08_*.py`, `09_*.py` |
| Track workflow | SequentialMemory | `10_*.py` |
| Local development | FileChatMessageHistory | `11_*.py` |
| Enterprise app | PostgresChatMessageHistory | `13_*.py` |
| Serverless app | DynamoDBChatMessageHistory | `14_*.py` |

---

## 📋 Memory Types Cheat Sheet

### Group 1: Basic Buffer Memories

```python
# 1. Full History (Unlimited)
from langchain.memory import ConversationBufferMemory
memory = ConversationBufferMemory()

# 2. Last K Messages (Limited)
from langchain.memory import ConversationBufferWindowMemory
memory = ConversationBufferWindowMemory(k=5)

# 3. Token Limited
from langchain.memory import ConversationTokenBufferMemory
memory = ConversationTokenBufferMemory(llm=llm, max_token_limit=500)
```

### Group 2: Summary Memories

```python
# 4. Pure Summary
from langchain.memory import ConversationSummaryMemory
memory = ConversationSummaryMemory(llm=llm)

# 5. Summary + Recent Buffer
from langchain.memory import ConversationSummaryBufferMemory
memory = ConversationSummaryBufferMemory(llm=llm, max_token_limit=500)
```

### Group 3: Semantic/Entity Memories

```python
# 6. Vector Search
from langchain.memory import VectorStoreRetrieverMemory
memory = VectorStoreRetrieverMemory(retriever=vectorstore.as_retriever())

# 7. Entity Tracking
from langchain.memory import ConversationEntityMemory
memory = ConversationEntityMemory(llm=llm)
```

### Group 4: Composite Memories

```python
# 8. Combined Memories
from langchain.memory import CombinedMemory
memory = CombinedMemory(memories=[buffer_mem, entity_mem])

# 9. Shared Read-Only
from langchain.memory import ReadOnlySharedMemory
memory = ReadOnlySharedMemory(memory=base_memory)

# 10. Sequential Workflow
from custom import SequentialMemory  # See file 10
memory = SequentialMemory()
```

### Group 5: Persistent Storage

```python
# 11. File Storage
from langchain.memory import FileChatMessageHistory
history = FileChatMessageHistory("session.json")

# 12. Redis
from langchain_community.chat_message_histories import RedisChatMessageHistory
history = RedisChatMessageHistory(session_id="user_1", url="redis://localhost:6379")

# 13. PostgreSQL
from langchain_community.chat_message_histories import PostgresChatMessageHistory
history = PostgresChatMessageHistory(session_id="user_1", connection_string="postgresql://...")

# 14. DynamoDB
from langchain_community.chat_message_histories import DynamoDBChatMessageHistory
history = DynamoDBChatMessageHistory(table_name="ChatHistory", session_id="user_1")
```

### Group 6: Advanced Custom (See file 15_16_17)

```python
# 15. Window with Overlap
memory = WindowMemory(window_size=5, overlap=1)

# 16. Checkpoint/Restore
memory = CheckpointMemory()
memory.create_checkpoint("checkpoint_1")
memory.restore_checkpoint("checkpoint_1")

# 17. Long-Term Semantic
memory = LongTermMemory(storage_file="long_term.json")
```

### Group 7: Cognitive Memories (See file 18_19_20)

```python
# 18. Episodic (Time-based experiences)
memory = EpisodicMemory()
memory.get_recent_episodes(5)

# 19. Semantic (Factual knowledge)
memory = SemanticMemory()
memory.add_fact("Python is a programming language", category="tech")

# 20. Procedural (How-to skills)
memory = ProceduralMemory()
memory.add_procedure("Deploy App", steps=["Build", "Test", "Deploy"])
```

---

## ⚡ Common Patterns

### Pattern 1: Basic Chatbot

```python
from langchain.memory import ConversationBufferMemory
from langchain.chains import ConversationChain
from langchain_openai import ChatOpenAI

memory = ConversationBufferMemory()
llm = ChatOpenAI()
conversation = ConversationChain(llm=llm, memory=memory)

response = conversation.predict(input="Hello!")
```

### Pattern 2: Persistent Chatbot

```python
from langchain.memory import ConversationBufferMemory
from langchain.memory import FileChatMessageHistory

history = FileChatMessageHistory(f"./sessions/{user_id}.json")
memory = ConversationBufferMemory(chat_memory=history)
conversation = ConversationChain(llm=llm, memory=memory)
```

### Pattern 3: Multi-Strategy Memory

```python
from langchain.memory import CombinedMemory, ConversationBufferMemory, ConversationEntityMemory

buffer = ConversationBufferMemory(memory_key="chat_history")
entities = ConversationEntityMemory(llm=llm, memory_key="entities")
memory = CombinedMemory(memories=[buffer, entities])
```

---

## 🎯 Decision Matrix

| Requirement | Recommended Memory |
|-------------|-------------------|
| Speed > Detail | ConversationBufferWindowMemory |
| Detail > Speed | ConversationBufferMemory |
| Balance | ConversationSummaryBufferMemory |
| Cost Optimization | ConversationSummaryMemory |
| Find Related Topics | VectorStoreRetrieverMemory |
| Track Entities | EntityMemory |
| Distributed System | RedisChatMessageHistory |
| Data Analytics | PostgresChatMessageHistory |
| Serverless | DynamoDBChatMessageHistory |
| Development | FileChatMessageHistory |
| Multi-Agent | CombinedMemory + ReadOnlySharedMemory |
| Workflow | SequentialMemory |

---

## 📦 Installation Snippets

### Minimal (In-Memory Only)
```bash
pip install langchain langchain-openai python-dotenv
```

### With Vector Store
```bash
pip install langchain langchain-openai faiss-cpu python-dotenv
```

### With Redis
```bash
pip install langchain langchain-community redis python-dotenv
```

### With PostgreSQL
```bash
pip install langchain langchain-community psycopg2-binary python-dotenv
```

### With DynamoDB
```bash
pip install langchain langchain-community boto3 python-dotenv
```

### Everything
```bash
pip install -r requirements.txt
```

---

## 🔧 Configuration Snippets

### .env File
```bash
# Required
OPENAI_API_KEY=sk-...

# Optional (based on needs)
REDIS_URL=redis://localhost:6379/0
POSTGRES_CONNECTION_STRING=postgresql://user:pass@localhost:5432/db
AWS_ACCESS_KEY_ID=...
AWS_SECRET_ACCESS_KEY=...
```

### Docker Services
```bash
# Redis
docker run -d -p 6379:6379 redis

# PostgreSQL
docker run -d -p 5432:5432 -e POSTGRES_PASSWORD=password postgres
```

---

## 🚀 Run Commands

```bash
# Interactive demo
python main_demo.py

# Specific demo
python 01_ConversationBufferMemory.py

# All cognitive memories
python 18_19_20_EpisodicSemanticProcedural.py
```

---

## 💡 Pro Tips

1. **Development:** Use `FileChatMessageHistory` (easy, no setup)
2. **Production:** Use `RedisChatMessageHistory` or `PostgresChatMessageHistory`
3. **Cost Saving:** Use `ConversationBufferWindowMemory` or `ConversationSummaryMemory`
4. **Personalization:** Combine `EntityMemory` with other types
5. **Long Conversations:** Use `ConversationSummaryBufferMemory`
6. **Multi-Agent:** Use `ReadOnlySharedMemory` to prevent conflicts
7. **Debugging:** Start with `ConversationBufferMemory` (see full history)

---

## 📊 Performance Comparison

| Memory | Latency | Memory Usage | Cost | Persistence |
|--------|---------|--------------|------|-------------|
| Buffer | ⚡ Fast | 📈 High | 💰 Low | ❌ No |
| Window | ⚡ Fast | 📊 Medium | 💰 Low | ❌ No |
| Summary | 🐢 Slow | 📉 Low | 💰💰 Medium | ❌ No |
| Vector | 📊 Medium | 📈 High | 💰💰 Medium | ⚠️ Optional |
| Redis | ⚡ Fast | 📉 Low | 💰 Low | ✅ Yes |
| Postgres | 📊 Medium | 📉 Low | 💰 Low | ✅ Yes |
| DynamoDB | ⚡ Fast | 📉 Low | 💰💰 Medium | ✅ Yes |

---

## 🎓 Learning Order

1. **Start:** `01_ConversationBufferMemory.py`
2. **Next:** `02_ConversationBufferWindowMemory.py`
3. **Then:** `04_ConversationSummaryMemory.py`
4. **Advanced:** `08_CombinedMemory.py`
5. **Production:** `11_FileChatMessageHistory.py` → `12_RedisChatMessageHistory.py`
6. **Expert:** `18_19_20_EpisodicSemanticProcedural.py`

---

**🎉 You're Ready!** Pick a memory type and start building!
