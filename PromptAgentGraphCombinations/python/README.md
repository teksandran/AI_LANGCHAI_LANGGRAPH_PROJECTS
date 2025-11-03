# Prompt + Agent + Graph Combinations (Python)

Comprehensive Python implementations of LangChain/LangGraph layer combinations for building sophisticated AI applications.

## Overview

This repository provides **6 production-ready Python implementations** demonstrating powerful combinations of Prompts, Agents, and Graphs using LangChain and LangGraph.

## Quick Start

### Installation

```bash
# Navigate to the python directory
cd python

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Setup environment
cp .env.example .env
# Edit .env and add your OPENAI_API_KEY
```

### Run Your First Example

```bash
python examples/01_react_tool_orchestration.py
```

## Examples

### 1. ReAct Agent with Tool Orchestration ⭐ Start Here

**File**: `examples/01_react_tool_orchestration.py`

**What it does**: Demonstrates reasoning-action loop with tool orchestration

**Use Case**: Action-oriented assistants (search, calculator, data fetcher)

**Key Features**:
- Natural ReAct pattern (Reasoning + Acting)
- Multiple tool coordination
- State-based execution tracking
- Automatic iteration control

**Run**:
```bash
python examples/01_react_tool_orchestration.py
```

---

### 2. Plan and Execute Agent

**File**: `examples/02_plan_and_execute.py`

**What it does**: Separates planning from execution for complex multi-step goals

**Use Case**: Long-horizon tasks (travel planning, workflow automation)

**Key Features**:
- Explicit planning phase
- Sequential step execution
- Dynamic replanning capability
- Context accumulation

**Run**:
```bash
python examples/02_plan_and_execute.py
```

---

### 3. Reflection Agent

**File**: `examples/03_reflection_agent.py`

**What it does**: Self-improvement through critique and revision

**Use Case**: Auto-correcting systems, quality validation

**Key Features**:
- Self-critique loop
- Multi-criteria evaluation
- Automatic revision
- Quality thresholds

**Run**:
```bash
python examples/03_reflection_agent.py
```

---

### 4. RAG (Retrieval-Augmented Generation)

**File**: `examples/04_rag_retrieval.py`

**What it does**: Grounded responses using document retrieval

**Use Case**: Document Q&A, knowledge bases

**Key Features**:
- FAISS vector store
- Semantic search
- Source citation
- Context-grounded generation

**Run**:
```bash
python examples/04_rag_retrieval.py
```

---

### 5. Router Agent with Conditional Edges

**File**: `examples/05_router_conditional.py`

**What it does**: Dynamic routing based on intent classification

**Use Case**: Multi-domain assistants, intent classification

**Key Features**:
- Intent classification
- Domain-specific handlers
- Conditional routing
- Specialized responses

**Run**:
```bash
python examples/05_router_conditional.py
```

---

### 6. Supervisor Multi-Agent System

**File**: `examples/06_supervisor_multiagent.py`

**What it does**: Coordinates multiple specialized agents

**Use Case**: Team coordination, hierarchical workflows

**Key Features**:
- Supervisor pattern
- Task delegation
- Specialized agents (researcher, analyst, writer, reviewer)
- Result aggregation

**Run**:
```bash
python examples/06_supervisor_multiagent.py
```

---

## Project Structure

```
python/
├── examples/
│   ├── 01_react_tool_orchestration.py    # ReAct pattern
│   ├── 02_plan_and_execute.py            # Plan & Execute
│   ├── 03_reflection_agent.py            # Reflection
│   ├── 04_rag_retrieval.py               # RAG
│   ├── 05_router_conditional.py          # Router
│   └── 06_supervisor_multiagent.py       # Supervisor
├── requirements.txt                       # Dependencies
├── pyproject.toml                         # Poetry config
├── .env.example                           # Environment template
└── README.md                              # This file
```

## Pattern Comparison

| Pattern | Complexity | Use Case | Key Strength |
|---------|------------|----------|--------------|
| **ReAct** | ⭐ | Tool-using agents | Natural reasoning loop |
| **Plan & Execute** | ⭐⭐ | Multi-step tasks | Strategic planning |
| **Reflection** | ⭐⭐ | Quality outputs | Self-correction |
| **RAG** | ⭐⭐ | Document Q&A | Grounded responses |
| **Router** | ⭐⭐ | Multi-domain | Dynamic routing |
| **Supervisor** | ⭐⭐⭐ | Team coordination | Specialized agents |

## Architecture

Each implementation follows a consistent 5-layer architecture:

```python
# Layer 1: Prompts
PROMPT_TEMPLATE = """..."""

# Layer 2: Tools (if applicable)
@tool
def my_tool(arg: str) -> str:
    ...

# Layer 3: State
class AgentState(TypedDict):
    ...

# Layer 4: Nodes
def agent_node(state: AgentState) -> AgentState:
    ...

# Layer 5: Graph
def create_graph() -> StateGraph:
    workflow = StateGraph(AgentState)
    workflow.add_node("node", agent_node)
    ...
    return workflow.compile()
```

## Key Features

### Production-Ready Code
- ✅ Type hints throughout
- ✅ Error handling
- ✅ Comprehensive logging
- ✅ State immutability
- ✅ Configurable parameters

### Educational
- ✅ Clear structure
- ✅ Extensive comments
- ✅ Multiple examples per pattern
- ✅ Real-world use cases

### Composable
- ✅ Modular design
- ✅ Reusable components
- ✅ Easy to extend
- ✅ Pattern composition

## Python-Specific Features

### Type Safety
```python
from typing import TypedDict, Annotated, List

class AgentState(TypedDict):
    messages: Annotated[list, add_messages]
    iterations: int
    max_iterations: int
```

### Decorators for Tools
```python
from langchain_core.tools import tool

@tool
def search_tool(query: str) -> str:
    """Search for information."""
    return execute_search(query)
```

### LangGraph State Management
```python
from langgraph.graph import StateGraph, END
from langgraph.graph.message import add_messages

workflow = StateGraph(AgentState)
workflow.add_node("reasoning", reasoning_node)
workflow.add_edge("reasoning", END)
```

## Dependencies

### Core
- `langchain>=0.1.0` - LangChain framework
- `langchain-openai>=0.0.5` - OpenAI integration
- `langgraph>=0.0.40` - Graph orchestration
- `python-dotenv>=1.0.0` - Environment variables
- `pydantic>=2.5.0` - Data validation

### Vector Store & Embeddings
- `faiss-cpu>=1.7.4` - Vector similarity search
- `tiktoken>=0.5.2` - Token counting

### Optional
- `langchain-anthropic>=0.1.0` - Claude integration
- `tavily-python>=0.3.0` - Real search API

## Common Patterns

### State Management
```python
def node(state: AgentState) -> AgentState:
    # Process state
    result = process(state)

    # Return new state (immutable update)
    return {
        **state,
        "new_field": result
    }
```

### Conditional Routing
```python
def should_continue(state: AgentState) -> str:
    if state["is_complete"]:
        return "end"
    if state["needs_tool"]:
        return "tool"
    return "continue"

workflow.add_conditional_edges(
    "node",
    should_continue,
    {
        "end": END,
        "tool": "tool_node",
        "continue": "next_node"
    }
)
```

### Tool Binding
```python
from langchain_openai import ChatOpenAI

llm = ChatOpenAI(model="gpt-4o-mini")
llm_with_tools = llm.bind_tools([search_tool, calculator_tool])

response = llm_with_tools.invoke(messages)
tool_calls = response.tool_calls
```

## Best Practices

### 1. Use Type Hints
```python
from typing import TypedDict, List, Dict

class State(TypedDict):
    query: str
    results: List[str]
    metadata: Dict[str, any]
```

### 2. Immutable State Updates
```python
# Good
return {**state, "new_field": value}

# Bad
state["new_field"] = value
return state
```

### 3. Error Handling
```python
def node(state: State) -> State:
    try:
        result = risky_operation(state)
        return {**state, "result": result, "error": None}
    except Exception as e:
        print(f"Error: {e}")
        return {**state, "result": None, "error": str(e)}
```

### 4. Logging
```python
def node(state: State) -> State:
    print(f"\n{'='*60}")
    print(f"Node: {node_name}")
    print(f"Input: {state['input']}")
    # ... process ...
    print(f"Output: {result}")
    return new_state
```

## Testing

### Unit Test Example
```python
def test_reasoning_node():
    state = {
        "query": "test",
        "results": [],
        "iteration": 0
    }

    result = reasoning_node(state)

    assert result["iteration"] == 1
    assert "results" in result
```

### Integration Test Example
```python
def test_full_graph():
    graph = create_react_graph()

    result = graph.invoke({
        "query": "What is 2+2?",
        "iterations": 0,
        "max_iterations": 5
    })

    assert result["iterations"] <= 5
    assert len(result["results"]) > 0
```

## Troubleshooting

### Issue: ModuleNotFoundError
**Solution**: Install dependencies
```bash
pip install -r requirements.txt
```

### Issue: OPENAI_API_KEY not found
**Solution**: Create .env file
```bash
cp .env.example .env
# Add your API key to .env
```

### Issue: FAISS import error
**Solution**: Install faiss-cpu
```bash
pip install faiss-cpu
```

### Issue: Token limit exceeded
**Solution**: Reduce max_iterations or chunk size
```python
state = {"max_iterations": 3}  # Reduce from 5

splitter = RecursiveCharacterTextSplitter(
    chunk_size=300,  # Reduce from 500
    chunk_overlap=30
)
```

## Performance Tips

### 1. Use Cheaper Models
```python
# For simple tasks
llm = ChatOpenAI(model="gpt-4o-mini")

# For complex reasoning
llm = ChatOpenAI(model="gpt-4")
```

### 2. Cache Embeddings
```python
from langchain.cache import InMemoryCache
from langchain.globals import set_llm_cache

set_llm_cache(InMemoryCache())
```

### 3. Limit Iterations
```python
state = {
    "max_iterations": 3,  # Prevent excessive iterations
    "iterations": 0
}
```

### 4. Batch Processing
```python
# Process multiple queries in one script run
for query in queries:
    result = graph.invoke({"query": query})
```

## Advanced Usage

### Custom Tools
```python
@tool
def custom_api_tool(endpoint: str, params: dict) -> str:
    """Call a custom API."""
    import requests
    response = requests.get(endpoint, params=params)
    return response.json()
```

### Streaming Responses
```python
async def stream_node(state: State) -> State:
    llm = ChatOpenAI(model="gpt-4o-mini", streaming=True)

    async for chunk in llm.astream(prompt):
        print(chunk.content, end="", flush=True)

    return state
```

### Human-in-the-Loop
```python
def approval_node(state: State) -> State:
    print(f"Proposed action: {state['action']}")
    approval = input("Approve? (y/n): ")

    return {
        **state,
        "approved": approval.lower() == "y"
    }
```

## Extension Ideas

### Easy
- Add more tools to ReAct agent
- Add new domains to Router
- Customize prompts for your domain
- Adjust iteration limits

### Medium
- Integrate real APIs (Tavily, SerpAPI)
- Add persistent vector store (Pinecone, Weaviate)
- Implement conversation memory
- Add custom evaluation metrics

### Advanced
- Combine multiple patterns (RAG + Supervisor)
- Add multi-modal support
- Implement distributed agents
- Build custom graph visualizations

## Resources

### Documentation
- [LangChain Python Docs](https://python.langchain.com/)
- [LangGraph Python Docs](https://langchain-ai.github.io/langgraph/)
- [OpenAI API Docs](https://platform.openai.com/docs)

### Related
- [JavaScript Implementation](../README.md) - JavaScript/TypeScript version
- [Architecture Guide](../ARCHITECTURE.md) - Deep dive into patterns
- [Pattern Reference](../PATTERNS.md) - Visual pattern guide

## Contributing

Contributions welcome! Please:
1. Follow existing code structure
2. Add type hints
3. Include docstrings
4. Test your code
5. Update README

## License

MIT License - See main project LICENSE file

## Support

For questions:
- Check example comments
- Review error messages
- Read LangChain/LangGraph docs
- Open GitHub issue

---

**Built with LangChain, LangGraph, and Python 🐍**

**Total Lines**: ~1,800 lines of production-ready Python code
