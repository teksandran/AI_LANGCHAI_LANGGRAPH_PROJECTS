# LangChain Chain Categories - Visual Guide

## 🗂️ Chain Type Taxonomy

```
LangChain Chains (24)
│
├── 🔹 BASIC CHAINS (3)
│   ├── 01. LLMChain
│   │   └── Single LLM call with prompt
│   ├── 02. SimpleSequentialChain
│   │   └── Output → Input chaining
│   └── 03. SequentialChain
│       └── Multiple I/O variables
│
├── 🔀 ROUTER CHAINS (2)
│   ├── 04. RouterChain
│   │   └── Dynamic routing logic
│   └── 05. MultiPromptChain
│       └── Route to prompt templates
│
├── 📄 DOCUMENT CHAINS (3)
│   ├── 06. RetrievalQAChain
│   │   └── Vector search + QA
│   ├── 07. ConversationalRetrievalChain
│   │   └── QA + Memory
│   └── 08. AnalyzeDocumentChain
│       └── Single doc analysis
│
├── 📚 DOCUMENT PROCESSING (4)
│   ├── 09. MapReduceDocumentsChain
│   │   └── Parallel → Combine
│   ├── 10. StuffDocumentsChain
│   │   └── All docs in one prompt
│   ├── 11. RefineDocumentsChain
│   │   └── Iterative refinement
│   └── 12. RetrievalChain
│       └── LCEL-based retrieval
│
├── 🎯 SPECIALIZED CHAINS (4)
│   ├── 13. SummarizationChain
│   │   └── Document summarization
│   ├── 14. ConversationalChain
│   │   └── Chat with memory
│   ├── 15. APIChain
│   │   └── NL → API calls
│   └── 16. SQLDatabaseChain
│       └── NL → SQL queries
│
├── 🚀 ADVANCED CHAINS (4)
│   ├── 17. PALChain
│   │   └── Generate & execute code
│   ├── 18. LLMMathChain
│   │   └── Math problem solving
│   ├── 19. HyDE Chain
│   │   └── Hypothetical docs
│   └── 20. ConstitutionalChain
│       └── Self-critique
│
└── 🔧 UTILITY CHAINS (4)
    ├── 21. TransformChain
    │   └── Data preprocessing
    ├── 22. EmbeddingChain
    │   └── Vector operations
    ├── 23. ValidationChain
    │   └── Output validation
    └── 24. MultiInputChain
        └── Multiple inputs
```

## 📊 Chain Selection Matrix

| Need | Chain Type | File # |
|------|------------|--------|
| **Simple prompt** | LLMChain | 01 |
| **Multi-step task** | SequentialChain | 03 |
| **Route to experts** | RouterChain | 04 |
| **Ask about docs** | RetrievalQAChain | 06 |
| **Chatbot** | ConversationalChain | 14 |
| **Summarize** | SummarizationChain | 13 |
| **API call** | APIChain | 15 |
| **Database query** | SQLDatabaseChain | 16 |
| **Math problem** | LLMMathChain | 18 |
| **Code generation** | PALChain | 17 |
| **Validate output** | ValidationChain | 23 |
| **Data transform** | TransformChain | 21 |

## 🎨 Chain Composition Patterns

### Pattern 1: Linear Pipeline
```
Input → Transform → LLM → Validate → Output
[21]      →      [01]  →   [23]   → Result
```

### Pattern 2: Document Processing
```
Documents → Split → Embed → Store → Retrieve → QA
              ↓       ↓       ↓        ↓        ↓
            [10]    [22]   Vector   [06]     Answer
```

### Pattern 3: Conversational
```
User Input → Retrieve Context → LLM + Memory → Response
              [06/07]            [14]          Answer
```

### Pattern 4: Multi-Step Reasoning
```
Question → Math Chain → PAL Chain → Validate → Answer
            [18]    →     [17]    →   [23]   → Result
```

### Pattern 5: Conditional Routing
```
Input → Router → ┬─ Path A (Physics) → Answer
 [04/05]         ├─ Path B (Math)    → Answer
                 └─ Path C (History) → Answer
```

## 🔄 Chain Complexity Levels

### ⭐ Level 1: Beginner
- **01** LLMChain
- **02** SimpleSequentialChain
- **14** ConversationalChain

### ⭐⭐ Level 2: Intermediate
- **03** SequentialChain
- **06** RetrievalQAChain
- **10** StuffDocumentsChain
- **13** SummarizationChain
- **21** TransformChain

### ⭐⭐⭐ Level 3: Advanced
- **04** RouterChain
- **07** ConversationalRetrievalChain
- **09** MapReduceDocumentsChain
- **11** RefineDocumentsChain
- **16** SQLDatabaseChain
- **22** EmbeddingChain
- **23** ValidationChain

### ⭐⭐⭐⭐ Level 4: Expert
- **05** MultiPromptChain
- **08** AnalyzeDocumentChain
- **15** APIChain
- **17** PALChain
- **18** LLMMathChain
- **19** HyDE Chain
- **20** ConstitutionalChain
- **24** MultiInputChain

## 🎯 Use Case → Chain Mapping

### Content Creation
```
Blog Post → SequentialChain [03]
  └─ Outline → Draft → Edit → Polish

Product Copy → MultiInputChain [24]
  └─ Features + Benefits + Audience → Copy

Summarization → SummarizationChain [13]
  └─ Long doc → Short summary
```

### Question Answering
```
Simple Q&A → LLMChain [01]
  └─ Question → Answer

Doc-based Q&A → RetrievalQAChain [06]
  └─ Question + Docs → Answer

Conversational Q&A → ConversationalRetrievalChain [07]
  └─ Question + History + Docs → Answer
```

### Data Processing
```
Transform Data → TransformChain [21]
  └─ Raw → Cleaned → Structured

Query Database → SQLDatabaseChain [16]
  └─ Natural language → SQL → Results

Call API → APIChain [15]
  └─ Natural language → API call → Results
```

### Advanced Reasoning
```
Math Problem → LLMMathChain [18]
  └─ Word problem → Calculation → Answer

Code Generation → PALChain [17]
  └─ Problem → Code → Execution → Result

Ethical AI → ConstitutionalChain [20]
  └─ Response → Critique → Revision → Final
```

## 🛠️ Chain Combination Recipes

### Recipe 1: Intelligent Content Pipeline
```python
# Input → Transform → Router → Validate → Output
TransformChain [21]
  ↓
RouterChain [04]
  ↓
ValidationChain [23]
  ↓
Result
```

### Recipe 2: Research Assistant
```python
# Question → Retrieve → Analyze → Summarize
RetrievalQAChain [06]
  ↓
AnalyzeDocumentChain [08]
  ↓
SummarizationChain [13]
  ↓
Answer
```

### Recipe 3: Smart Chatbot
```python
# Input → Route → (API/DB/Docs) → Validate → Response
ConversationalChain [14]
  ↓
RouterChain [04] → APIChain [15]
                 → SQLDatabaseChain [16]
                 → RetrievalQAChain [06]
  ↓
ValidationChain [23]
  ↓
Response
```

### Recipe 4: Document Intelligence
```python
# Upload → Split → Embed → HyDE → Retrieve → Answer
Documents
  ↓
StuffDocumentsChain [10] (if small)
MapReduceDocumentsChain [09] (if large)
  ↓
HyDE Chain [19]
  ↓
RetrievalQAChain [06]
  ↓
Answer
```

## 📈 Chain Performance Characteristics

| Chain | Speed | Quality | Cost | Complexity |
|-------|-------|---------|------|------------|
| LLMChain | ⚡⚡⚡ | ⭐⭐ | 💰 | 🔧 |
| SequentialChain | ⚡⚡ | ⭐⭐⭐ | 💰💰 | 🔧🔧 |
| RouterChain | ⚡⚡ | ⭐⭐⭐ | 💰💰 | 🔧🔧🔧 |
| RetrievalQA | ⚡⚡ | ⭐⭐⭐⭐ | 💰💰 | 🔧🔧 |
| MapReduce | ⚡ | ⭐⭐⭐⭐ | 💰💰💰 | 🔧🔧🔧 |
| RefineChain | ⚡ | ⭐⭐⭐⭐⭐ | 💰💰💰💰 | 🔧🔧🔧 |
| ConstitutionalChain | ⚡ | ⭐⭐⭐⭐⭐ | 💰💰💰 | 🔧🔧🔧🔧 |

Legend:
- ⚡ Speed (more = faster)
- ⭐ Quality (more = better)
- 💰 Cost (more = expensive)
- 🔧 Complexity (more = complex)

## 🎓 Learning Roadmap

```
Week 1: Foundations
├─ Day 1-2: LLMChain [01]
├─ Day 3-4: SimpleSequentialChain [02]
└─ Day 5-7: SequentialChain [03]

Week 2: Documents
├─ Day 1-2: StuffDocumentsChain [10]
├─ Day 3-4: RetrievalQAChain [06]
└─ Day 5-7: ConversationalRetrievalChain [07]

Week 3: Specialization
├─ Day 1-2: ConversationalChain [14]
├─ Day 3-4: SummarizationChain [13]
└─ Day 5-7: SQLDatabaseChain [16]

Week 4: Advanced
├─ Day 1-2: RouterChain [04]
├─ Day 3-4: PALChain [17]
└─ Day 5-7: All others
```

## 🏆 Best Practices by Category

### Basic Chains
✅ Start simple, add complexity
✅ Use verbose mode
✅ Handle errors gracefully

### Document Chains
✅ Choose right chunking strategy
✅ Optimize embeddings
✅ Monitor token usage

### Advanced Chains
✅ Test thoroughly
✅ Add fallbacks
✅ Validate outputs

### Utility Chains
✅ Reusable components
✅ Clear transformations
✅ Type checking

---

**Navigate by number**: Just refer to the 01-24 prefix!
**Navigate by category**: Use the tree structure above!
**Navigate by use case**: Check the mapping tables!

Happy exploring! 🚀
