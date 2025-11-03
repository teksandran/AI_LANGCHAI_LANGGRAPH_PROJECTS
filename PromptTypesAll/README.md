# LangChain & LangGraph Prompt Templates - Complete Guide

A comprehensive collection of **all** LangChain and LangGraph prompt template patterns with working, runnable code examples.

## Table of Contents

- [Overview](#overview)
- [Installation](#installation)
- [Project Structure](#project-structure)
- [Prompt Types Covered](#prompt-types-covered)
- [Usage Guide](#usage-guide)
- [Examples](#examples)
- [Best Practices](#best-practices)

## Overview

This repository contains **30+ prompt template patterns** for LangChain and LangGraph, organized into 7 comprehensive modules:

1. **Basic Prompts** - Core template types
2. **Advanced Prompts** - Complex patterns and selectors
3. **Message Prompts** - Chat-specific templates
4. **RAG & Contextual** - Retrieval and memory-aware prompts
5. **Agent Prompts** - Reasoning and action patterns
6. **LangGraph Prompts** - Workflow and routing patterns
7. **Complete Example** - Full working multi-agent system

## Installation

### Prerequisites

- Python 3.9+
- OpenAI API key (for running examples with LLM)

### Setup

```bash
# Clone or download this repository
cd CodePractice

# Create virtual environment (recommended)
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Set up environment variables
cp .env.example .env
# Edit .env and add your OPENAI_API_KEY
```

## Project Structure

```
CodePractice/
├── 01_basic_prompts.py              # Basic templates
├── 02_advanced_prompts.py           # Advanced patterns
├── 03_message_prompts.py            # Message templates
├── 04_rag_contextual_prompts.py     # RAG & memory
├── 05_agent_prompts.py              # Agent patterns
├── 06_langgraph_prompts.py          # LangGraph routing
├── 07_complete_langgraph_example.py # Full workflow
├── requirements.txt                 # Dependencies
├── .env.example                     # Environment template
└── README.md                        # This file
```

## Prompt Types Covered

### 📌 Basic Prompts (01_basic_prompts.py)

- ✅ **PromptTemplate** - Basic string templates with variables
- ✅ **ChatPromptTemplate** - Multi-message chat templates
- ✅ **StringPromptTemplate** - Custom base class implementation
- ✅ **LCEL Prompt Expression** - LangChain Expression Language chains
- ✅ Partial Prompts - Pre-filled templates

### 🚀 Advanced Prompts (02_advanced_prompts.py)

- ✅ **FewShotPromptTemplate** - In-context learning with examples
- ✅ **DynamicPromptTemplate** - Length-based example selection
- ✅ **ExampleSelectorPromptTemplate** - Semantic similarity selection
- ✅ **StructuredPromptTemplate** - JSON/Pydantic output parsing
- ✅ **ConditionalPromptTemplate** - State-based template switching
- ✅ **MultiPromptTemplate / RouterPrompt** - Query-based routing

### 💬 Message Prompts (03_message_prompts.py)

- ✅ **HumanMessagePromptTemplate** - User message templates
- ✅ **SystemMessagePromptTemplate** - System context templates
- ✅ **AIMessagePromptTemplate** - AI response templates
- ✅ **MessagesPlaceholder** - Dynamic conversation history
- ✅ Function/Tool Messages - Advanced message types
- ✅ Conversational Chains - Multi-turn conversations

### 🔍 RAG & Contextual Prompts (04_rag_contextual_prompts.py)

- ✅ **RAGPromptTemplate** - Retrieval-augmented generation
- ✅ Source Citation - RAG with document references
- ✅ **ContextualPrompt (Memory-Aware)** - Conversation memory
- ✅ Summary Memory - Long conversation handling
- ✅ **OutputParser-Bound Prompt** - Structured output binding
- ✅ Hybrid RAG + Memory - Combined approach
- ✅ Multi-Document RAG - Ranked source handling

### 🤖 Agent Prompts (05_agent_prompts.py)

- ✅ **ReActPrompt (Reason + Act)** - Reasoning + action loop
- ✅ **SupervisorPrompt** - Multi-agent coordination
- ✅ **ToolUsePrompt** - Effective tool utilization
- ✅ **Self-Ask Prompt** - Decomposing complex questions
- ✅ **Tree-of-Thought Prompt** - Multiple reasoning paths
- ✅ **Critic / Evaluator Prompt** - Output evaluation
- ✅ **PlanPrompt** - Step-by-step planning
- ✅ **ReflectionPrompt** - Self-improvement iteration
- ✅ **Human-in-the-Loop Prompt (HITL)** - Critical decisions
- ✅ **GoalPrompt / ObjectivePrompt** - Goal-oriented execution

### 🌐 LangGraph Prompts (06_langgraph_prompts.py)

- ✅ **RouterPrompt (Node-Switch)** - Workflow routing
- ✅ State-Based Routing - LangGraph state machines
- ✅ **Meta-Prompt / PolicyPrompt** - Prompt generation & policies
- ✅ **MCPPrompt / RemoteToolPrompt** - External service calls
- ✅ Multi-Agent Workflow - Coordinated agent systems
- ✅ Conditional Routing - Dynamic workflow paths
- ✅ Supervisor Pattern - Worker coordination
- ✅ Checkpoint/Recovery - Fault tolerance

### 🎯 Complete Example (07_complete_langgraph_example.py)

- ✅ Full multi-agent workflow
- ✅ State management
- ✅ Conditional routing
- ✅ Checkpointing
- ✅ All prompt types integrated

## Usage Guide

### Running Individual Examples

Each file can be run independently:

```bash
# Basic prompts
python 01_basic_prompts.py

# Advanced prompts
python 02_advanced_prompts.py

# Message prompts
python 03_message_prompts.py

# RAG & contextual
python 04_rag_contextual_prompts.py

# Agent prompts
python 05_agent_prompts.py

# LangGraph prompts
python 06_langgraph_prompts.py

# Complete workflow (requires OpenAI API key)
python 07_complete_langgraph_example.py
```

### Using Specific Prompt Types

Import and use any prompt pattern in your code:

```python
from langchain.prompts import PromptTemplate, ChatPromptTemplate

# Basic template
prompt = PromptTemplate.from_template("Translate {text} to {language}")
result = prompt.format(text="Hello", language="Spanish")

# Chat template
chat_prompt = ChatPromptTemplate.from_messages([
    ("system", "You are a {role}"),
    ("human", "{input}")
])
messages = chat_prompt.format_messages(role="teacher", input="Explain AI")
```

## Examples

### Example 1: Simple PromptTemplate

```python
from langchain.prompts import PromptTemplate

template = "Write a {length} paragraph about {topic}"
prompt = PromptTemplate.from_template(template)

formatted = prompt.format(length="short", topic="quantum computing")
print(formatted)
# Output: Write a short paragraph about quantum computing
```

### Example 2: FewShot Learning

```python
from langchain.prompts import FewShotPromptTemplate, PromptTemplate

examples = [
    {"input": "happy", "output": "sad"},
    {"input": "tall", "output": "short"}
]

example_prompt = PromptTemplate(
    input_variables=["input", "output"],
    template="Input: {input}\nOutput: {output}"
)

few_shot_prompt = FewShotPromptTemplate(
    examples=examples,
    example_prompt=example_prompt,
    prefix="Give antonyms:",
    suffix="Input: {word}\nOutput:",
    input_variables=["word"]
)

print(few_shot_prompt.format(word="hot"))
```

### Example 3: RAG Pattern

```python
from langchain.prompts import PromptTemplate

rag_template = """Answer based on context:

Context: {context}
Question: {question}

Answer:"""

rag_prompt = PromptTemplate.from_template(rag_template)

result = rag_prompt.format(
    context="Python was created by Guido van Rossum in 1991.",
    question="Who created Python?"
)
```

### Example 4: ReAct Agent

```python
from langchain.prompts import PromptTemplate

react_template = """Question: {question}

Thought: {thought}
Action: {action}
Action Input: {action_input}
Observation: {observation}

Final Answer:"""

react_prompt = PromptTemplate.from_template(react_template)
```

### Example 5: Multi-Agent LangGraph

See `07_complete_langgraph_example.py` for a full working example with:
- Router agent
- Researcher agent
- Analyzer agent
- Coder agent
- Reviewer agent
- State management
- Conditional routing

## Best Practices

### 1. Choose the Right Prompt Type

- **Simple tasks**: Use `PromptTemplate`
- **Chat applications**: Use `ChatPromptTemplate`
- **Learning from examples**: Use `FewShotPromptTemplate`
- **RAG applications**: Use RAG-specific patterns
- **Agents**: Use ReAct, ToolUse, or Supervisor patterns
- **Workflows**: Use LangGraph routing patterns

### 2. Template Design

```python
# ❌ Bad: Vague instructions
"Tell me about {topic}"

# ✅ Good: Clear, specific instructions
"""You are an expert teacher. Explain {topic} to a {audience}.

Include:
1. Simple definition
2. Real-world example
3. Common misconceptions

Keep it under {word_count} words."""
```

### 3. Variable Naming

```python
# ❌ Bad: Generic names
"{input}", "{data}", "{stuff}"

# ✅ Good: Descriptive names
"{user_question}", "{retrieved_context}", "{analysis_results}"
```

### 4. Error Handling

```python
from langchain.prompts import PromptTemplate

try:
    prompt = PromptTemplate.from_template("Answer: {question}")
    result = prompt.format(question="What is AI?")
except KeyError as e:
    print(f"Missing variable: {e}")
```

### 5. Output Parsing

```python
from langchain_core.output_parsers import JsonOutputParser
from pydantic import BaseModel, Field

class Answer(BaseModel):
    answer: str = Field(description="The answer")
    confidence: float = Field(description="Confidence 0-1")

parser = JsonOutputParser(pydantic_object=Answer)
prompt = PromptTemplate(
    template="Answer this question:\n{format_instructions}\n\nQ: {question}",
    input_variables=["question"],
    partial_variables={"format_instructions": parser.get_format_instructions()}
)
```

### 6. Memory Management

```python
from langchain.memory import ConversationBufferMemory
from langchain.prompts import MessagesPlaceholder

memory = ConversationBufferMemory(return_messages=True)

prompt = ChatPromptTemplate.from_messages([
    ("system", "You are a helpful assistant"),
    MessagesPlaceholder(variable_name="history"),
    ("human", "{input}")
])
```

### 7. Testing Prompts

```python
# Test with edge cases
test_cases = [
    {"input": "normal case"},
    {"input": ""},  # empty
    {"input": "very " * 100 + "long input"},  # long
    {"input": "special chars: @#$%"},  # special
]

for case in test_cases:
    try:
        result = prompt.format(**case)
        assert result, "Empty result!"
    except Exception as e:
        print(f"Failed on {case}: {e}")
```

## Advanced Topics

### Chaining Prompts with LCEL

```python
from langchain_core.runnables import RunnablePassthrough

chain = (
    {"context": retriever, "question": RunnablePassthrough()}
    | prompt
    | llm
    | output_parser
)

result = chain.invoke("What is LangChain?")
```

### Streaming Responses

```python
from langchain_openai import ChatOpenAI

llm = ChatOpenAI(streaming=True)
chain = prompt | llm

for chunk in chain.stream({"input": "Tell me a story"}):
    print(chunk.content, end="", flush=True)
```

### Async Execution

```python
import asyncio

async def run_async():
    result = await chain.ainvoke({"input": "Async question"})
    return result

asyncio.run(run_async())
```

## Troubleshooting

### Issue: "Missing API key"

```bash
# Make sure .env file exists and contains:
OPENAI_API_KEY=sk-your-key-here
```

### Issue: "Module not found"

```bash
# Reinstall dependencies
pip install -r requirements.txt --upgrade
```

### Issue: Examples not running

- Check Python version (3.9+)
- Verify virtual environment is activated
- Ensure all dependencies installed
- Check API key is set correctly

## Contributing

Feel free to add more prompt patterns or improve existing examples!

## Resources

- [LangChain Documentation](https://python.langchain.com/)
- [LangGraph Documentation](https://langchain-ai.github.io/langgraph/)
- [OpenAI API Reference](https://platform.openai.com/docs/api-reference)

## License

MIT License - Feel free to use in your projects!

## Author

Created as a comprehensive reference for LangChain and LangGraph prompt engineering.

---

**Note**: This repository contains working examples of ALL major prompt template patterns. Each file is self-contained and can be run independently. Some examples require an OpenAI API key to see full functionality.
