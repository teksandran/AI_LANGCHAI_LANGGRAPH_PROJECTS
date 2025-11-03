# 📚 LangChain Chain Types - Complete Index

## 🚀 Quick Navigation

### New to LangChain?
1. Start here → [QUICKSTART.md](QUICKSTART.md) (5 minutes)
2. Then read → [README.md](README.md) (comprehensive guide)
3. Keep handy → [CHEATSHEET.md](CHEATSHEET.md) (quick reference)

### Ready to Code?
```bash
python main.py  # Interactive menu
```

### Need Specific Info?
- 📋 [All Chain Categories](CHAIN_CATEGORIES.md)
- 📊 [Project Summary](PROJECT_SUMMARY.md)
- 📝 [This Index](INDEX.md)

---

## 📖 Documentation Files

| File | Purpose | Best For |
|------|---------|----------|
| [QUICKSTART.md](QUICKSTART.md) | Get started in 5 min | Beginners |
| [README.md](README.md) | Full documentation | Everyone |
| [CHEATSHEET.md](CHEATSHEET.md) | Quick code reference | Developers |
| [CHAIN_CATEGORIES.md](CHAIN_CATEGORIES.md) | Visual organization | Learning |
| [PROJECT_SUMMARY.md](PROJECT_SUMMARY.md) | Project overview | Understanding scope |
| [INDEX.md](INDEX.md) | This file | Navigation |

---

## 💻 Implementation Files (24 Chains)

### 🔹 Basic Chains

| # | File | Chain Type | Complexity |
|---|------|------------|------------|
| 01 | [01_llm_chain.py](01_llm_chain.py) | LLMChain | ⭐ |
| 02 | [02_simple_sequential_chain.py](02_simple_sequential_chain.py) | SimpleSequentialChain | ⭐ |
| 03 | [03_sequential_chain.py](03_sequential_chain.py) | SequentialChain | ⭐⭐ |

**When to use:**
- Need basic LLM prompting → #01
- Simple multi-step process → #02
- Complex multi-step with multiple I/O → #03

---

### 🔀 Router Chains

| # | File | Chain Type | Complexity |
|---|------|------------|------------|
| 04 | [04_router_chain.py](04_router_chain.py) | RouterChain | ⭐⭐⭐ |
| 05 | [05_multi_prompt_chain.py](05_multi_prompt_chain.py) | MultiPromptChain | ⭐⭐⭐⭐ |

**When to use:**
- Route to different experts → #04
- Content-specific processing → #05

---

### 📄 Document Chains

| # | File | Chain Type | Complexity |
|---|------|------------|------------|
| 06 | [06_retrieval_qa_chain.py](06_retrieval_qa_chain.py) | RetrievalQAChain | ⭐⭐ |
| 07 | [07_conversational_retrieval_chain.py](07_conversational_retrieval_chain.py) | ConversationalRetrievalChain | ⭐⭐⭐ |
| 08 | [08_analyze_document_chain.py](08_analyze_document_chain.py) | AnalyzeDocumentChain | ⭐⭐⭐⭐ |

**When to use:**
- Q&A over documents → #06
- Chatbot with docs → #07
- Single doc analysis → #08

---

### 📚 Document Processing Chains

| # | File | Chain Type | Complexity |
|---|------|------------|------------|
| 09 | [09_map_reduce_documents_chain.py](09_map_reduce_documents_chain.py) | MapReduceDocumentsChain | ⭐⭐⭐ |
| 10 | [10_stuff_documents_chain.py](10_stuff_documents_chain.py) | StuffDocumentsChain | ⭐⭐ |
| 11 | [11_refine_documents_chain.py](11_refine_documents_chain.py) | RefineDocumentsChain | ⭐⭐⭐ |
| 12 | [12_retrieval_chain.py](12_retrieval_chain.py) | RetrievalChain (LCEL) | ⭐⭐⭐ |

**When to use:**
- Many large documents → #09
- Few small documents → #10
- Highest quality summary → #11
- Modern LCEL approach → #12

---

### 🎯 Specialized Chains

| # | File | Chain Type | Complexity |
|---|------|------------|------------|
| 13 | [13_summarization_chain.py](13_summarization_chain.py) | SummarizationChain | ⭐⭐ |
| 14 | [14_conversational_chain.py](14_conversational_chain.py) | ConversationalChain | ⭐⭐ |
| 15 | [15_api_chain.py](15_api_chain.py) | APIChain | ⭐⭐⭐⭐ |
| 16 | [16_sql_database_chain.py](16_sql_database_chain.py) | SQLDatabaseChain | ⭐⭐⭐ |

**When to use:**
- Summarize documents → #13
- Build chatbot → #14
- Natural language to API → #15
- Natural language to SQL → #16

---

### 🚀 Advanced Chains

| # | File | Chain Type | Complexity |
|---|------|------------|------------|
| 17 | [17_pal_chain.py](17_pal_chain.py) | PALChain | ⭐⭐⭐⭐ |
| 18 | [18_llm_math_chain.py](18_llm_math_chain.py) | LLMMathChain | ⭐⭐⭐ |
| 19 | [19_hyde_chain.py](19_hyde_chain.py) | HyDE Chain | ⭐⭐⭐⭐ |
| 20 | [20_constitutional_chain.py](20_constitutional_chain.py) | ConstitutionalChain | ⭐⭐⭐⭐ |

**When to use:**
- Generate & execute code → #17
- Solve math problems → #18
- Better semantic search → #19
- Ethical AI & self-critique → #20

---

### 🔧 Utility Chains

| # | File | Chain Type | Complexity |
|---|------|------------|------------|
| 21 | [21_transform_chain.py](21_transform_chain.py) | TransformChain | ⭐⭐ |
| 22 | [22_embedding_chain.py](22_embedding_chain.py) | EmbeddingChain | ⭐⭐⭐ |
| 23 | [23_validation_chain.py](23_validation_chain.py) | ValidationChain | ⭐⭐⭐ |
| 24 | [24_multi_input_chain.py](24_multi_input_chain.py) | MultiInputChain | ⭐⭐⭐⭐ |

**When to use:**
- Data preprocessing → #21
- Custom embeddings → #22
- Validate outputs → #23
- Multiple data sources → #24

---

## 🎯 Find by Use Case

### I want to build a...

#### 📝 Content Generator
→ Start with [01_llm_chain.py](01_llm_chain.py)
→ Add steps: [03_sequential_chain.py](03_sequential_chain.py)
→ Validate: [23_validation_chain.py](23_validation_chain.py)

#### 💬 Chatbot
→ Simple: [14_conversational_chain.py](14_conversational_chain.py)
→ With docs: [07_conversational_retrieval_chain.py](07_conversational_retrieval_chain.py)
→ With routing: [04_router_chain.py](04_router_chain.py)

#### 📚 Document Q&A System
→ Basic: [06_retrieval_qa_chain.py](06_retrieval_qa_chain.py)
→ Conversational: [07_conversational_retrieval_chain.py](07_conversational_retrieval_chain.py)
→ Better search: [19_hyde_chain.py](19_hyde_chain.py)

#### 🔢 Math Solver
→ Use: [18_llm_math_chain.py](18_llm_math_chain.py)
→ Or: [17_pal_chain.py](17_pal_chain.py)

#### 🗄️ Database Assistant
→ SQL: [16_sql_database_chain.py](16_sql_database_chain.py)

#### 🌐 API Integration
→ Use: [15_api_chain.py](15_api_chain.py)

#### 📄 Document Summarizer
→ Small docs: [10_stuff_documents_chain.py](10_stuff_documents_chain.py)
→ Large docs: [09_map_reduce_documents_chain.py](09_map_reduce_documents_chain.py)
→ Best quality: [11_refine_documents_chain.py](11_refine_documents_chain.py)
→ Quick way: [13_summarization_chain.py](13_summarization_chain.py)

---

## 🎓 Learning Paths

### Path 1: Complete Beginner (1 week)
```
Day 1-2: Setup + 01_llm_chain.py
Day 3-4: 02_simple_sequential_chain.py
Day 5-7: 03_sequential_chain.py + 14_conversational_chain.py
```

### Path 2: Document Processing (1 week)
```
Day 1-2: 10_stuff_documents_chain.py
Day 3-4: 06_retrieval_qa_chain.py
Day 5-6: 09_map_reduce_documents_chain.py
Day 7: 13_summarization_chain.py
```

### Path 3: Advanced Features (2 weeks)
```
Week 1:
- 04_router_chain.py
- 07_conversational_retrieval_chain.py
- 16_sql_database_chain.py

Week 2:
- 17_pal_chain.py
- 19_hyde_chain.py
- 20_constitutional_chain.py
```

### Path 4: Production Ready (2 weeks)
```
Week 1: Core chains (01-08)
Week 2: Utilities (21-24) + Advanced (17-20)
```

---

## 🛠️ Configuration Files

| File | Purpose |
|------|---------|
| [requirements.txt](requirements.txt) | Python dependencies |
| [.env.example](.env.example) | Environment variables template |
| [main.py](main.py) | Interactive menu runner |

---

## 📊 Quick Stats

- **Total Files**: 32
- **Chain Implementations**: 24
- **Documentation Pages**: 6
- **Code Examples**: 100+
- **Lines of Code**: 3,500+

---

## 🎯 Common Workflows

### Workflow 1: Research Assistant
```
1. Upload docs → 06_retrieval_qa_chain.py
2. Ask questions → 07_conversational_retrieval_chain.py
3. Summarize findings → 13_summarization_chain.py
```

### Workflow 2: Content Pipeline
```
1. Generate outline → 01_llm_chain.py
2. Write sections → 03_sequential_chain.py
3. Validate quality → 23_validation_chain.py
```

### Workflow 3: Data Analysis
```
1. Query database → 16_sql_database_chain.py
2. Process results → 21_transform_chain.py
3. Generate insights → 01_llm_chain.py
```

### Workflow 4: Smart Assistant
```
1. Route query → 04_router_chain.py
2. Execute (API/SQL/Docs) → 15/16/06
3. Validate response → 23_validation_chain.py
```

---

## 🔍 Search Index

### By Keyword

**"chat"** → 14, 07
**"document"** → 06, 07, 08, 09, 10, 11, 13
**"api"** → 15
**"database"** → 16
**"math"** → 17, 18
**"validate"** → 23
**"route"** → 04, 05
**"transform"** → 21
**"embed"** → 22, 19
**"summarize"** → 13, 09, 10, 11
**"sequential"** → 02, 03
**"memory"** → 07, 14
**"code"** → 17
**"ethical"** → 20

---

## 📞 Getting Help

1. **Read the docs**
   - Start: [QUICKSTART.md](QUICKSTART.md)
   - Reference: [CHEATSHEET.md](CHEATSHEET.md)
   - Full info: [README.md](README.md)

2. **Run examples**
   ```bash
   python main.py
   ```

3. **Check individual files**
   - Each has inline comments
   - Examples show usage
   - Error handling included

4. **Explore categories**
   - [CHAIN_CATEGORIES.md](CHAIN_CATEGORIES.md)
   - Visual organization
   - Use case mapping

---

## ✅ Pre-flight Checklist

Before starting:
- [ ] Python 3.8+ installed
- [ ] `pip install -r requirements.txt` completed
- [ ] `.env` file created with OpenAI API key
- [ ] Read [QUICKSTART.md](QUICKSTART.md)

---

## 🎉 You're Ready!

Choose your path:
- 🎓 **Learning?** → Start with [QUICKSTART.md](QUICKSTART.md)
- 💻 **Coding?** → Run `python main.py`
- 📖 **Reference?** → Use [CHEATSHEET.md](CHEATSHEET.md)
- 🔍 **Exploring?** → Check [CHAIN_CATEGORIES.md](CHAIN_CATEGORIES.md)

---

**Last Updated**: 2025-10-23
**Version**: 1.0.0
**Status**: ✅ Complete

Happy chain building! 🚀🔗
