# Quick Start Guide

Get up and running with LangChain Chain Types in 5 minutes!

## Step 1: Install Dependencies

```bash
pip install -r requirements.txt
```

## Step 2: Set Up OpenAI API Key

1. Copy the example environment file:
```bash
cp .env.example .env
```

2. Edit `.env` and add your OpenAI API key:
```
OPENAI_API_KEY=sk-your-key-here
```

Get your API key from: https://platform.openai.com/api-keys

## Step 3: Run Your First Chain

Try the simplest chain - LLMChain:

```bash
python 01_llm_chain.py
```

You should see output like:
```
=== LLMChain Example ===
Result: "AquaPure Bottles" or similar company name
```

## Step 4: Explore More Chains

### Interactive Menu (Recommended)
```bash
python main.py
```

Navigate through all 24 chains using the interactive menu!

### Run Specific Chains
```bash
# Try a sequential chain
python 02_simple_sequential_chain.py

# Try retrieval-based QA
python 06_retrieval_qa_chain.py

# Try math problems
python 18_llm_math_chain.py
```

## Popular Chain Examples

### 1. Simple Chat (ConversationalChain)
```bash
python 14_conversational_chain.py
```
See how to build a chatbot with memory.

### 2. Document Q&A (RetrievalQAChain)
```bash
python 06_retrieval_qa_chain.py
```
Ask questions about documents.

### 3. SQL Queries (SQLDatabaseChain)
```bash
python 16_sql_database_chain.py
```
Query databases using natural language.

### 4. Math Problems (LLMMathChain)
```bash
python 18_llm_math_chain.py
```
Solve complex calculations.

## Troubleshooting

### "ModuleNotFoundError"
```bash
pip install -r requirements.txt
```

### "OpenAI API key not found"
Make sure your `.env` file exists and contains your API key.

### "Rate limit exceeded"
You're making too many requests. Wait a moment and try again.

## Next Steps

1. Read [README.md](README.md) for detailed documentation
2. Modify examples to fit your use case
3. Combine multiple chains for complex workflows
4. Explore the LangChain documentation: https://python.langchain.com/

## Quick Reference

| Chain Type | File | Use Case |
|------------|------|----------|
| LLMChain | 01 | Basic prompting |
| Sequential | 02-03 | Multi-step workflows |
| Router | 04-05 | Dynamic routing |
| Retrieval | 06-08 | Document Q&A |
| Summarization | 13 | Text summarization |
| Conversational | 14 | Chatbots |
| API | 15 | API interactions |
| SQL | 16 | Database queries |
| Math | 18 | Calculations |
| Validation | 23 | Output checking |

Happy coding! 🚀
