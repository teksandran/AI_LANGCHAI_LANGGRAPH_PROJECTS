# Get Started - LangChain & LangGraph Prompt Templates

Welcome! This guide will help you get up and running in 5 minutes.

## 🚀 Quick Start (5 Minutes)

### Step 1: Install Dependencies (2 min)

```bash
# Install required packages
pip install -r requirements.txt
```

### Step 2: Set Up Environment (1 min)

```bash
# Copy the example env file
cp .env.example .env

# Edit .env and add your OpenAI API key
# OPENAI_API_KEY=sk-your-key-here
```

**Note**: You can run most examples without an API key! They will show the prompt templates. Only the examples that actually call the LLM need the API key.

### Step 3: Test Installation (1 min)

```bash
# Run the test suite
python test_all_prompts.py
```

You should see:
```
✅ PASS: Imports
✅ PASS: Environment
✅ PASS: Basic Prompts
...
🎉 All tests passed!
```

### Step 4: Run Examples (1 min)

```bash
# Start with basic prompts
python 01_basic_prompts.py

# Try advanced patterns
python 02_advanced_prompts.py

# See a complete workflow (requires API key)
python 07_complete_langgraph_example.py
```

---

## 📚 What's Included

### 7 Complete Modules

1. **[01_basic_prompts.py](01_basic_prompts.py)** - Start here!
   - PromptTemplate
   - ChatPromptTemplate
   - LCEL chains
   - Partial prompts

2. **[02_advanced_prompts.py](02_advanced_prompts.py)**
   - FewShotPromptTemplate
   - Dynamic example selection
   - Structured outputs
   - Conditional prompts
   - Router prompts

3. **[03_message_prompts.py](03_message_prompts.py)**
   - HumanMessagePromptTemplate
   - SystemMessagePromptTemplate
   - AIMessagePromptTemplate
   - MessagesPlaceholder
   - Conversational chains

4. **[04_rag_contextual_prompts.py](04_rag_contextual_prompts.py)**
   - RAG templates
   - Source citation
   - Memory-aware prompts
   - Output parser binding
   - Multi-document RAG

5. **[05_agent_prompts.py](05_agent_prompts.py)**
   - ReAct (Reason + Act)
   - Supervisor pattern
   - Tool use
   - Self-Ask
   - Tree of Thought
   - Critic/Evaluator
   - Plan & Reflect
   - HITL (Human-in-the-Loop)
   - Goal tracking

6. **[06_langgraph_prompts.py](06_langgraph_prompts.py)**
   - Router prompts
   - State-based routing
   - Meta-prompts
   - Policy prompts
   - MCP/Remote tools
   - Multi-agent workflows

7. **[07_complete_langgraph_example.py](07_complete_langgraph_example.py)**
   - Full working example
   - Multi-agent system
   - State management
   - Conditional routing
   - Checkpointing

### 📖 Documentation

- **[README.md](README.md)** - Full documentation
- **[QUICK_REFERENCE.md](QUICK_REFERENCE.md)** - Cheat sheet
- **[GET_STARTED.md](GET_STARTED.md)** - This file

---

## 💡 Your First Prompt

Let's create your first prompt in 30 seconds:

```python
from langchain.prompts import PromptTemplate

# Create a template
prompt = PromptTemplate.from_template(
    "You are a {role}. {task}"
)

# Use it
result = prompt.format(
    role="Python expert",
    task="Explain list comprehensions"
)

print(result)
# Output: You are a Python expert. Explain list comprehensions
```

That's it! You've created a prompt template.

---

## 🎯 Common Use Cases

### Use Case 1: Simple Q&A

```python
from langchain.prompts import PromptTemplate

qa_prompt = PromptTemplate.from_template(
    "Question: {question}\nAnswer:"
)
```

**File**: [01_basic_prompts.py](01_basic_prompts.py)

### Use Case 2: Chatbot with Memory

```python
from langchain.prompts import ChatPromptTemplate, MessagesPlaceholder

chat_prompt = ChatPromptTemplate.from_messages([
    ("system", "You are a helpful assistant"),
    MessagesPlaceholder("history"),
    ("human", "{input}")
])
```

**File**: [03_message_prompts.py](03_message_prompts.py)

### Use Case 3: RAG System

```python
rag_prompt = PromptTemplate.from_template("""
Answer based on context:

Context: {context}
Question: {question}

Answer:
""")
```

**File**: [04_rag_contextual_prompts.py](04_rag_contextual_prompts.py)

### Use Case 4: Agent with Tools

```python
react_prompt = PromptTemplate.from_template("""
Question: {question}
Thought: I need to think about this
Action: {action}
Action Input: {action_input}
Observation: {observation}
Final Answer:
""")
```

**File**: [05_agent_prompts.py](05_agent_prompts.py)

### Use Case 5: Multi-Agent Workflow

See complete working example in:
**File**: [07_complete_langgraph_example.py](07_complete_langgraph_example.py)

---

## 🛠️ Customization

### Modify Templates

All templates are easy to modify. Just edit the string:

```python
# Original
template = "Answer: {question}"

# Customized
template = """You are an expert.
Provide a detailed answer with examples.

Question: {question}

Answer:"""
```

### Add Variables

```python
# Add more variables
template = "You are {role} helping {user} with {task}"

prompt.format(
    role="teacher",
    user="students",
    task="math homework"
)
```

### Chain Prompts

```python
from langchain_openai import ChatOpenAI
from langchain_core.output_parsers import StrOutputParser

# Create a chain
chain = prompt | ChatOpenAI() | StrOutputParser()

# Use it
result = chain.invoke({"question": "What is AI?"})
```

---

## 🔍 Explore by Topic

### I want to learn about...

- **Basic prompts** → Run `python 01_basic_prompts.py`
- **Learning from examples** → Run `python 02_advanced_prompts.py`
- **Chat applications** → Run `python 03_message_prompts.py`
- **Question answering** → Run `python 04_rag_contextual_prompts.py`
- **AI agents** → Run `python 05_agent_prompts.py`
- **Complex workflows** → Run `python 06_langgraph_prompts.py`
- **Complete system** → Run `python 07_complete_langgraph_example.py`

### I want to build...

- **A chatbot** → See [03_message_prompts.py](03_message_prompts.py)
- **A Q&A system** → See [04_rag_contextual_prompts.py](04_rag_contextual_prompts.py)
- **An AI agent** → See [05_agent_prompts.py](05_agent_prompts.py)
- **Multi-agent system** → See [07_complete_langgraph_example.py](07_complete_langgraph_example.py)

---

## 🐛 Troubleshooting

### Problem: "No module named 'langchain'"

**Solution**:
```bash
pip install -r requirements.txt
```

### Problem: "Missing OpenAI API key"

**Solution**:
1. Create `.env` file
2. Add: `OPENAI_API_KEY=your-key-here`
3. Or run examples without LLM calls (they'll still show prompts)

### Problem: Examples not working

**Solution**:
```bash
# Run the test suite
python test_all_prompts.py

# Check what failed and install missing packages
```

### Problem: Import errors

**Solution**:
```bash
# Make sure you're in the right directory
cd CodePractice

# Reinstall packages
pip install -r requirements.txt --upgrade
```

---

## 📖 Learning Path

### Beginner (1-2 hours)
1. Read [README.md](README.md) overview
2. Run `python 01_basic_prompts.py`
3. Run `python 02_advanced_prompts.py`
4. Read [QUICK_REFERENCE.md](QUICK_REFERENCE.md)

### Intermediate (2-4 hours)
1. Run `python 03_message_prompts.py`
2. Run `python 04_rag_contextual_prompts.py`
3. Modify examples to your needs
4. Build a simple chatbot

### Advanced (4-8 hours)
1. Run `python 05_agent_prompts.py`
2. Run `python 06_langgraph_prompts.py`
3. Run `python 07_complete_langgraph_example.py`
4. Build a multi-agent system

### Expert (8+ hours)
1. Study all files in detail
2. Customize for your use case
3. Combine multiple patterns
4. Build production systems

---

## 🎓 Resources

### In This Repository
- [README.md](README.md) - Complete documentation
- [QUICK_REFERENCE.md](QUICK_REFERENCE.md) - Quick lookup
- [test_all_prompts.py](test_all_prompts.py) - Test suite

### External Resources
- [LangChain Docs](https://python.langchain.com/)
- [LangGraph Docs](https://langchain-ai.github.io/langgraph/)
- [Prompt Engineering Guide](https://www.promptingguide.ai/)

---

## ✅ Next Steps

1. ✅ Install dependencies
2. ✅ Run test suite
3. ✅ Try examples
4. ⬜ Pick a use case
5. ⬜ Customize templates
6. ⬜ Build your application

---

## 💪 You're Ready!

You now have:
- ✅ 30+ prompt template patterns
- ✅ Working code examples
- ✅ Complete documentation
- ✅ Test suite
- ✅ Learning resources

**Start with**: `python 01_basic_prompts.py`

**Need help?** Check [README.md](README.md) or [QUICK_REFERENCE.md](QUICK_REFERENCE.md)

Happy coding! 🚀
