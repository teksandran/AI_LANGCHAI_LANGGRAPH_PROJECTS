# LangGraph Advanced Constructs

A comprehensive collection of advanced LangGraph patterns and implementations demonstrating the equivalent of LangChain chain types and beyond.

## Overview

This repository contains working implementations of 15+ advanced graph patterns using LangGraph, showcasing how to build complex, stateful, multi-actor AI applications.

## Features

### Core Graph Patterns

1. **StateGraph** - Basic stateful graph with conditional routing
2. **ConditionalEdge / RouterEdge** - Dynamic routing based on state
3. **SubGraph / NestedGraph** - Composable graph hierarchies
4. **ReActGraph** - Reasoning + Acting pattern (ReAct)
5. **PlanAndExecuteGraph** - Separate planning from execution
6. **ReflectionGraph** - Self-improvement through reflection
7. **MultiAgentGraph** - Collaborative multi-agent systems
8. **EventDrivenGraph** - Event-based reactive systems
9. **HumanInLoopGraph (HITL)** - Human approval workflows
10. **ToolOrchestrationGraph** - Intelligent tool selection and execution
11. **MemoryAugmentedGraph** - Context-aware processing with memory
12. **EvaluatorGraph** - Quality assessment and validation
13. **RAGGraph** - Retrieval-Augmented Generation
14. **SupervisorGraph** - Hierarchical task management

## Installation

```bash
# Clone the repository
git clone <repository-url>
cd ChainTypeEquivalantLangGraph

# Create virtual environment (recommended)
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

## Configuration

Create a `.env` file based on `.env.example`:

```bash
cp .env.example .env
```

Edit `.env` and add your API keys:

```
OPENAI_API_KEY=your_openai_api_key_here
LANGCHAIN_API_KEY=your_langchain_api_key_here  # Optional
LANGCHAIN_TRACING_V2=true  # Optional
LANGCHAIN_PROJECT=langgraph-advanced-constructs  # Optional
```

## Usage

### Interactive Mode

Run the main script to access an interactive menu:

```bash
python main.py
```

### Run All Examples

Execute all graph patterns sequentially:

```bash
python main.py --all
```

### Run Individual Examples

Each graph pattern has its own standalone file:

```bash
# StateGraph example
python state_graph_example.py

# ReAct pattern
python react_graph.py

# Multi-agent collaboration
python multi_agent_graph.py

# And so on...
```

## File Structure

```
ChainTypeEquivalantLangGraph/
│
├── main.py                              # Main entry point with interactive menu
├── base_nodes.py                        # Base node types (LLMNode, ToolNode, PromptNode)
│
├── state_graph_example.py               # StateGraph with ConditionalEdge/RouterEdge
├── subgraph_nested_example.py           # SubGraph and NestedGraph patterns
├── react_graph.py                       # ReAct (Reasoning + Acting) pattern
├── plan_execute_graph.py                # Plan-and-Execute pattern
├── reflection_graph.py                  # Reflection and self-improvement
├── multi_agent_graph.py                 # Multi-agent collaboration
├── event_driven_hitl_graph.py           # Event-driven and Human-in-the-Loop
├── tool_orchestration_memory_graph.py   # Tool orchestration and memory systems
├── evaluator_rag_supervisor_graph.py    # Evaluator, RAG, and Supervisor patterns
│
├── requirements.txt                     # Python dependencies
├── .env.example                         # Environment variable template
└── README.md                            # This file
```

## Graph Pattern Details

### 1. StateGraph with Conditional Routing

Basic stateful graph with dynamic routing based on state values.

```python
from state_graph_example import create_state_graph

graph = create_state_graph()
result = graph.invoke({
    "messages": [HumanMessage(content="What is the weather?")],
    "current_step": "start",
    "confidence": 0.0,
    "next_action": ""
})
```

**Use Cases:**
- Chatbots with context
- Workflow automation
- Decision trees

### 2. ReActGraph (Reasoning + Acting)

Implements the ReAct pattern where the agent alternates between reasoning and taking actions.

```python
from react_graph import create_react_graph

graph = create_react_graph()
result = graph.invoke({
    "messages": [HumanMessage(content="Calculate 25 * 37")],
    "iterations": 0,
    "max_iterations": 5
})
```

**Use Cases:**
- Tool-using agents
- Research assistants
- Problem-solving agents

### 3. PlanAndExecuteGraph

Separates planning from execution, allowing for adaptive task completion.

```python
from plan_execute_graph import create_plan_execute_graph

graph = create_plan_execute_graph()
result = graph.invoke({
    "original_task": "Create a blog post about AI",
    "plan": [],
    "executed_steps": []
})
```

**Use Cases:**
- Complex task automation
- Project management
- Multi-step workflows

### 4. ReflectionGraph

Self-improvement pattern where outputs are reflected upon and revised.

```python
from reflection_graph import create_reflection_graph

graph = create_reflection_graph()
result = graph.invoke({
    "task": "Write a technical explanation",
    "max_revisions": 3
})
```

**Use Cases:**
- Content improvement
- Code review
- Quality assurance

### 5. MultiAgentGraph

Multiple specialized agents collaborate to complete tasks.

```python
from multi_agent_graph import create_multi_agent_graph

graph = create_multi_agent_graph()
result = graph.invoke({
    "task": "Create a comprehensive guide"
})
```

**Use Cases:**
- Complex problem-solving
- Research and analysis
- Content creation pipelines

### 6. HumanInLoopGraph (HITL)

Incorporates human feedback and approval into the workflow.

```python
from event_driven_hitl_graph import create_hitl_graph

graph = create_hitl_graph()
result = graph.invoke({
    "task": "Draft a technical specification"
})
```

**Use Cases:**
- Content approval workflows
- Compliance checking
- Quality control

### 7. ToolOrchestrationGraph

Intelligently selects and orchestrates multiple tools.

```python
from tool_orchestration_memory_graph import create_tool_orchestration_graph

graph = create_tool_orchestration_graph()
result = graph.invoke({
    "task": "Search and analyze data"
})
```

**Use Cases:**
- Complex data processing
- Multi-tool automation
- API orchestration

### 8. MemoryAugmentedGraph

Maintains short-term and long-term memory for context-aware processing.

```python
from tool_orchestration_memory_graph import create_memory_augmented_graph

graph = create_memory_augmented_graph()
result = graph.invoke({
    "task": "Continue our previous discussion",
    "short_term_memory": [],
    "long_term_memory": {}
})
```

**Use Cases:**
- Conversational AI
- Personalized assistants
- Context-aware applications

### 9. RAGGraph (Retrieval-Augmented Generation)

Retrieves relevant information before generating responses.

```python
from evaluator_rag_supervisor_graph import create_rag_graph

graph = create_rag_graph()
result = graph.invoke({
    "query": "What is LangGraph?"
})
```

**Use Cases:**
- Question answering systems
- Knowledge bases
- Documentation assistants

### 10. SupervisorGraph

Hierarchical pattern where a supervisor coordinates multiple worker agents.

```python
from evaluator_rag_supervisor_graph import create_supervisor_graph

graph = create_supervisor_graph()
result = graph.invoke({
    "task": "Create a technical document"
})
```

**Use Cases:**
- Complex workflows
- Team coordination
- Task delegation

## Advanced Features

### Nested Graphs

Compose graphs within graphs for hierarchical processing:

```python
from subgraph_nested_example import create_nested_graph

graph = create_nested_graph()
```

### Event-Driven Processing

React to events dynamically:

```python
from event_driven_hitl_graph import create_event_driven_graph

graph = create_event_driven_graph()
```

### Evaluation Systems

Assess quality with multiple evaluators:

```python
from evaluator_rag_supervisor_graph import create_evaluator_graph

graph = create_evaluator_graph()
```

## Best Practices

1. **State Management**: Always define clear state schemas using TypedDict
2. **Error Handling**: Implement proper error handling in node functions
3. **Modularity**: Keep node functions focused and reusable
4. **Testing**: Test individual nodes before composing graphs
5. **Monitoring**: Use LangSmith for tracing and debugging (optional)

## Common Patterns

### Conditional Routing

```python
def route_function(state: MyState) -> Literal["option_a", "option_b"]:
    if state.get("condition"):
        return "option_a"
    return "option_b"

workflow.add_conditional_edges(
    "decision_node",
    route_function,
    {
        "option_a": "node_a",
        "option_b": "node_b"
    }
)
```

### Looping

```python
def should_continue(state: MyState) -> Literal["continue", "end"]:
    if state.get("iterations") < state.get("max_iterations"):
        return "continue"
    return "end"

workflow.add_conditional_edges(
    "processing_node",
    should_continue,
    {
        "continue": "processing_node",  # Loop back
        "end": END
    }
)
```

### State Accumulation

```python
from typing import Annotated
import operator

class AccumulatingState(TypedDict):
    messages: Annotated[list[BaseMessage], operator.add]  # Accumulates
    count: int  # Replaces
```

## Troubleshooting

### Common Issues

**Issue**: ImportError for langchain modules
```bash
pip install --upgrade langgraph langchain langchain-openai
```

**Issue**: OpenAI API key not found
- Ensure `.env` file exists and contains `OPENAI_API_KEY`
- Make sure `python-dotenv` is installed

**Issue**: Graph execution hangs
- Check for infinite loops in conditional edges
- Verify all paths lead to END or have proper exit conditions

## Contributing

Contributions are welcome! Please feel free to submit issues or pull requests.

## Resources

- [LangGraph Documentation](https://langchain-ai.github.io/langgraph/)
- [LangChain Documentation](https://python.langchain.com/)
- [OpenAI API Reference](https://platform.openai.com/docs/api-reference)

## License

MIT License - feel free to use this code for learning and development.

## Acknowledgments

This project demonstrates advanced patterns for building with LangGraph, inspired by:
- LangChain's chain abstractions
- Agent architectures from research papers
- Production AI application patterns

## Support

For questions or issues:
1. Check the [LangGraph documentation](https://langchain-ai.github.io/langgraph/)
2. Review example files in this repository
3. Open an issue on GitHub

---

**Note**: This is an educational project demonstrating LangGraph patterns. For production use, ensure proper error handling, monitoring, and security measures.
