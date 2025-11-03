# Quick Reference Guide - All Prompt Types

## 🎯 Quick Lookup Table

| Prompt Type | Use Case | File | Function |
|-------------|----------|------|----------|
| **PromptTemplate** | Basic string templates | 01 | `example_prompt_template()` |
| **ChatPromptTemplate** | Multi-turn conversations | 01 | `example_chat_prompt_template()` |
| **StringPromptTemplate** | Custom base class | 01 | `example_custom_string_prompt()` |
| **LCEL Expression** | Chain composition | 01 | `example_lcel_prompt()` |
| **FewShotPromptTemplate** | Learning from examples | 02 | `example_few_shot_prompt()` |
| **DynamicPromptTemplate** | Length-based selection | 02 | `example_dynamic_few_shot()` |
| **StructuredPromptTemplate** | JSON outputs | 02 | `example_structured_prompt()` |
| **ConditionalPromptTemplate** | State-based switching | 02 | `example_conditional_prompt()` |
| **MultiPromptTemplate** | Query routing | 02 | `example_multi_prompt()` |
| **ExampleSelectorPrompt** | Semantic selection | 02 | `example_semantic_selector()` |
| **HumanMessagePrompt** | User messages | 03 | `example_human_message_template()` |
| **SystemMessagePrompt** | System context | 03 | `example_system_message_template()` |
| **AIMessagePrompt** | AI responses | 03 | `example_ai_message_template()` |
| **MessagesPlaceholder** | Dynamic history | 03 | `example_messages_placeholder()` |
| **RAGPromptTemplate** | Retrieval QA | 04 | `example_rag_prompt()` |
| **ContextualPrompt** | Memory-aware | 04 | `example_contextual_memory_prompt()` |
| **OutputParser-Bound** | Structured parsing | 04 | `example_output_parser_prompt()` |
| **ReActPrompt** | Reasoning + Acting | 05 | `example_react_prompt()` |
| **SupervisorPrompt** | Multi-agent coord | 05 | `example_supervisor_prompt()` |
| **ToolUsePrompt** | Tool interaction | 05 | `example_tool_use_prompt()` |
| **Self-Ask Prompt** | Question decomposition | 05 | `example_self_ask_prompt()` |
| **Tree-of-Thought** | Multiple reasoning | 05 | `example_tree_of_thought()` |
| **Critic/Evaluator** | Output evaluation | 05 | `example_critic_prompt()` |
| **PlanPrompt** | Step planning | 05 | `example_plan_prompt()` |
| **ReflectionPrompt** | Self-improvement | 05 | `example_reflection_prompt()` |
| **HITL Prompt** | Human approval | 05 | `example_hitl_prompt()` |
| **Goal/ObjectivePrompt** | Goal tracking | 05 | `example_goal_prompt()` |
| **RouterPrompt** | Node switching | 06 | `example_router_prompt()` |
| **Meta-Prompt** | Prompt generation | 06 | `example_meta_prompt()` |
| **PolicyPrompt** | Decision policies | 06 | `example_policy_prompt()` |
| **MCPPrompt** | Remote services | 06 | `example_mcp_prompt()` |

---

## 📝 Code Snippets by Use Case

### Basic Q&A

```python
from langchain.prompts import PromptTemplate

prompt = PromptTemplate.from_template("Answer: {question}")
```

### Chat Application

```python
from langchain.prompts import ChatPromptTemplate

prompt = ChatPromptTemplate.from_messages([
    ("system", "You are {role}"),
    ("human", "{input}")
])
```

### Few-Shot Learning

```python
from langchain.prompts import FewShotPromptTemplate

few_shot = FewShotPromptTemplate(
    examples=[{"q": "2+2", "a": "4"}],
    example_prompt=example_template,
    suffix="Q: {input}"
)
```

### RAG System

```python
rag_template = """Context: {context}
Question: {question}
Answer:"""

prompt = PromptTemplate.from_template(rag_template)
```

### Agent with Tools

```python
react_template = """Question: {question}
Thought: {thought}
Action: {action}
Observation: {observation}
Final Answer:"""
```

### Router/Classifier

```python
router = PromptTemplate.from_template(
    "Classify '{query}' as: technical/sales/general"
)
```

### With Memory

```python
from langchain.prompts import MessagesPlaceholder

prompt = ChatPromptTemplate.from_messages([
    ("system", "Assistant"),
    MessagesPlaceholder("history"),
    ("human", "{input}")
])
```

### Structured Output

```python
from langchain_core.output_parsers import JsonOutputParser
from pydantic import BaseModel

class Output(BaseModel):
    answer: str
    confidence: float

parser = JsonOutputParser(pydantic_object=Output)
prompt = PromptTemplate(
    template="{format_instructions}\n{question}",
    partial_variables={
        "format_instructions": parser.get_format_instructions()
    }
)
```

---

## 🔧 Common Patterns

### Pattern 1: Basic Chain

```python
chain = prompt | llm | output_parser
result = chain.invoke({"input": "question"})
```

### Pattern 2: With Retriever

```python
from langchain_core.runnables import RunnablePassthrough

chain = (
    {"context": retriever, "question": RunnablePassthrough()}
    | prompt
    | llm
)
```

### Pattern 3: Streaming

```python
for chunk in chain.stream({"input": "question"}):
    print(chunk.content, end="")
```

### Pattern 4: Async

```python
result = await chain.ainvoke({"input": "question"})
```

### Pattern 5: Batch

```python
results = chain.batch([
    {"input": "q1"},
    {"input": "q2"}
])
```

---

## 🎨 Template Design Patterns

### Minimal

```python
"{input}"
```

### Standard

```python
"""Question: {question}
Context: {context}
Answer:"""
```

### Detailed

```python
"""Role: {role}

Task: {task}

Requirements:
- {requirement1}
- {requirement2}

Format: {format}

Output:"""
```

### Expert

```python
"""You are {persona} with expertise in {domain}.

Context:
{context}

Guidelines:
1. {guideline1}
2. {guideline2}

Question: {question}

Reasoning:
{reasoning_steps}

Final Answer:
{format_spec}"""
```

---

## 🚀 Performance Tips

### 1. Partial Variables

```python
# Pre-fill static variables
prompt = prompt.partial(role="assistant")
```

### 2. Template Validation

```python
# Check variables
print(prompt.input_variables)
```

### 3. Caching

```python
# LangChain caches by default
# Use same prompts for cache hits
```

### 4. Token Optimization

```python
# Use shorter templates
# Remove unnecessary examples
# Summarize long contexts
```

---

## 🐛 Debugging

### Check Template

```python
print(prompt.template)
print(prompt.input_variables)
```

### Test Formatting

```python
formatted = prompt.format(**test_inputs)
print(formatted)
```

### Validate Output

```python
result = chain.invoke(test_input)
assert result, "Empty output"
assert "expected_text" in result
```

---

## 📚 When to Use What

### Use **PromptTemplate** when:
- Simple string substitution
- Single-turn interactions
- No chat history needed

### Use **ChatPromptTemplate** when:
- Multi-turn conversations
- Need system/user/ai roles
- Building chatbots

### Use **FewShotPromptTemplate** when:
- Need examples for context
- Teaching model new patterns
- Improving consistency

### Use **RAGPromptTemplate** when:
- Question answering over docs
- Need source attribution
- Combining retrieval + generation

### Use **ReActPrompt** when:
- Building agents
- Tool use required
- Multi-step reasoning

### Use **RouterPrompt** when:
- Multiple specialized agents
- Conditional workflows
- Dynamic routing

---

## 🔗 Cheat Sheet

| Need | Solution |
|------|----------|
| Variables in text | `PromptTemplate` |
| Chat messages | `ChatPromptTemplate` |
| Examples | `FewShotPromptTemplate` |
| Memory | `MessagesPlaceholder` |
| JSON output | `JsonOutputParser` |
| Retrieval | RAG pattern |
| Tools | ReAct pattern |
| Planning | Plan/Reflect pattern |
| Routing | Router pattern |
| Evaluation | Critic pattern |

---

## 💡 Pro Tips

1. **Start simple**: Use `PromptTemplate` first
2. **Add examples**: Use FewShot for consistency
3. **Structure output**: Use parsers early
4. **Test edge cases**: Empty, long, special chars
5. **Version templates**: Track changes
6. **Measure performance**: Token count, latency
7. **User feedback**: Iterate based on results

---

## 🎓 Learning Path

1. **Beginner**: Start with `01_basic_prompts.py`
2. **Intermediate**: Move to `02_advanced_prompts.py`
3. **Advanced**: Study `05_agent_prompts.py`
4. **Expert**: Build with `07_complete_langgraph_example.py`

---

**Quick Start**: Run any file to see examples in action!

```bash
python 01_basic_prompts.py
```
