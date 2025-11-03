# LangGraph Patterns - Complete Implementation Examples

A comprehensive collection of 14 different LangGraph patterns, each demonstrating a specific workflow architecture with working, runnable code.

## 📋 Overview

This repository contains fully implemented examples of various LangGraph patterns, from basic stateful workflows to advanced multi-agent systems. Each example is self-contained and demonstrates best practices for building production-ready agentic applications.

## 🗂️ Graph Patterns Included

| File | Pattern | Description | Key Concepts |
|------|---------|-------------|--------------|
| [01_state_graph.py](01_state_graph.py) | **StateGraph** | Basic stateful workflow with conditional routing | State management, conditional edges, loops |
| [02_conditional_edge.py](02_conditional_edge.py) | **ConditionalEdge** | Dynamic routing based on state | Complex routing, decision trees, multi-path |
| [03_subgraph.py](03_subgraph.py) | **SubGraph** | Nested graph composition | Modular graphs, reusable components |
| [04_react_graph.py](04_react_graph.py) | **ReActGraph** | Reasoning + Acting pattern | Tool usage, thought-action-observation loop |
| [05_plan_execute_graph.py](05_plan_execute_graph.py) | **PlanAndExecuteGraph** | Separate planning from execution | Dynamic planning, adaptive execution |
| [06_reflection_graph.py](06_reflection_graph.py) | **ReflectionGraph** | Self-evaluation and improvement | Iterative refinement, self-critique |
| [07_multi_agent_graph.py](07_multi_agent_graph.py) | **MultiAgentGraph** | Multi-agent collaboration | Agent coordination, task delegation |
| [08_event_driven_graph.py](08_event_driven_graph.py) | **EventDrivenGraph** | Event-based reactive systems | Event handling, reactive workflows |
| [09_human_in_loop_graph.py](09_human_in_loop_graph.py) | **HumanInLoopGraph** | Human approval workflows | Approval gates, interactive workflows |
| [10_tool_orchestration_graph.py](10_tool_orchestration_graph.py) | **ToolOrchestrationGraph** | Dynamic tool selection | Intelligent tool choice, tool chaining |
| [11_memory_augmented_graph.py](11_memory_augmented_graph.py) | **MemoryAugmentedGraph** | Context-aware processing | Conversational memory, personalization |
| [12_evaluator_graph.py](12_evaluator_graph.py) | **EvaluatorGraph** | Quality assessment | Multi-dimensional scoring, validation |
| [13_rag_graph.py](13_rag_graph.py) | **RAGGraph** | Retrieval-Augmented Generation | Document retrieval, context augmentation |
| [14_supervisor_graph.py](14_supervisor_graph.py) | **SupervisorGraph** | Hierarchical task management | Task breakdown, agent supervision |

## 🚀 Quick Start

### Prerequisites

- Python 3.9 or higher
- pip package manager

### Installation

1. Clone or download this repository

2. Install dependencies:
```bash
pip install -r requirements.txt
```

### Running Examples

Each example is a standalone Python script that can be run independently:

```bash
# Run any example
python 01_state_graph.py
python 02_conditional_edge.py
# ... etc
```

All examples include:
- Multiple test cases
- Detailed console output
- Inline documentation
- Clear visualization of execution flow

## 📚 Pattern Details

### 1. StateGraph - Basic Stateful Workflow
**Use Case:** Simple workflows with state management and conditional routing

**Key Features:**
- State persistence across nodes
- Conditional edge routing
- Loop-back patterns for iteration

**Example:** A workflow that processes data through multiple iterations with validation checkpoints.

---

### 2. ConditionalEdge - Dynamic Routing
**Use Case:** Decision trees and complex branching logic

**Key Features:**
- Multi-level routing
- Priority-based decisions
- Type-based handler selection

**Example:** Request routing system that classifies inputs and routes to appropriate handlers.

---

### 3. SubGraph - Nested Composition
**Use Case:** Modular, reusable workflow components

**Key Features:**
- Nested graph execution
- Subgraph encapsulation
- Modular composition

**Example:** Data processing pipeline with separate validation and processing subgraphs.

---

### 4. ReActGraph - Reasoning + Acting
**Use Case:** Tool-using agents that reason about actions

**Key Features:**
- Thought-Action-Observation loop
- Tool integration
- Iterative problem solving

**Example:** Agent that uses calculator and search tools to answer questions.

---

### 5. PlanAndExecuteGraph - Planning Separation
**Use Case:** Complex tasks requiring upfront planning

**Key Features:**
- Plan generation
- Step-by-step execution
- Replanning on failures

**Example:** Project deployment system with dynamic replanning capabilities.

---

### 6. ReflectionGraph - Self-Improvement
**Use Case:** Quality refinement through iteration

**Key Features:**
- Self-critique
- Iterative improvement
- Quality validation

**Example:** Content generation with automatic revision based on self-evaluation.

---

### 7. MultiAgentGraph - Collaboration
**Use Case:** Tasks requiring multiple specialized agents

**Key Features:**
- Agent coordination
- Task delegation
- Output aggregation

**Example:** Research report generation with researcher, analyst, writer, and reviewer agents.

---

### 8. EventDrivenGraph - Reactive Systems
**Use Case:** Real-time event processing

**Key Features:**
- Event queue processing
- Event classification
- Metrics aggregation

**Example:** System monitoring with event classification and alerting.

---

### 9. HumanInLoopGraph - Human Approval
**Use Case:** Workflows requiring human oversight

**Key Features:**
- Approval gates
- Human checkpoints
- Audit trails

**Example:** Financial approval system with automated review and human oversight.

---

### 10. ToolOrchestrationGraph - Tool Selection
**Use Case:** Dynamic tool selection and execution

**Key Features:**
- Intent analysis
- Tool selection
- Multi-tool coordination

**Example:** Query handler that intelligently selects and chains multiple tools.

---

### 11. MemoryAugmentedGraph - Context Awareness
**Use Case:** Conversational applications with memory

**Key Features:**
- Memory storage and retrieval
- Context tracking
- Personalization

**Example:** Conversational assistant that remembers user history and context.

---

### 12. EvaluatorGraph - Quality Assessment
**Use Case:** Multi-dimensional quality evaluation

**Key Features:**
- Multiple evaluation criteria
- Scoring and feedback
- Quality gates

**Example:** Content evaluator with multiple quality dimensions and recommendations.

---

### 13. RAGGraph - Retrieval-Augmented Generation
**Use Case:** Grounded generation with document retrieval

**Key Features:**
- Document retrieval
- Context augmentation
- Citation generation

**Example:** Question-answering system with document-grounded responses.

---

### 14. SupervisorGraph - Hierarchical Management
**Use Case:** Complex task coordination

**Key Features:**
- Task breakdown
- Agent assignment
- Progress monitoring

**Example:** Project management system with supervisor coordinating multiple agents.

## 🎯 Use Case Matrix

| Pattern | Best For | Complexity | Real-World Example |
|---------|----------|------------|-------------------|
| StateGraph | Simple workflows | Low | Data validation pipeline |
| ConditionalEdge | Routing logic | Low-Medium | Customer support triage |
| SubGraph | Modular systems | Medium | ETL pipeline |
| ReActGraph | Tool-using agents | Medium | Research assistant |
| PlanAndExecuteGraph | Long tasks | Medium-High | Deployment automation |
| ReflectionGraph | Quality work | Medium | Content creation |
| MultiAgentGraph | Team tasks | High | Report generation |
| EventDrivenGraph | Real-time systems | Medium-High | Monitoring system |
| HumanInLoopGraph | Compliance | Medium | Approval workflows |
| ToolOrchestrationGraph | Action systems | Medium-High | Virtual assistant |
| MemoryAugmentedGraph | Conversations | Medium | Chatbot |
| EvaluatorGraph | Quality control | Medium | Code review |
| RAGGraph | Knowledge Q&A | Medium-High | Documentation bot |
| SupervisorGraph | Complex projects | High | Task management |

## 🔧 Customization

Each example is designed to be easily customizable:

1. **State Schema**: Modify the `TypedDict` definitions to add/remove fields
2. **Node Functions**: Implement your own business logic in node functions
3. **Routing Logic**: Adjust conditional routing functions for your needs
4. **Tools**: Replace simulated tools with real integrations

## 📖 Learning Path

**Beginner:**
1. Start with `01_state_graph.py` to understand basics
2. Move to `02_conditional_edge.py` for routing
3. Try `03_subgraph.py` for composition

**Intermediate:**
4. Explore `04_react_graph.py` for tool usage
5. Study `06_reflection_graph.py` for iteration
6. Learn `09_human_in_loop_graph.py` for interactive workflows

**Advanced:**
7. Master `07_multi_agent_graph.py` for collaboration
8. Understand `10_tool_orchestration_graph.py` for complex orchestration
9. Build with `14_supervisor_graph.py` for hierarchical systems

## 🤝 Integration with LLMs

While these examples use simulated logic, they're designed to easily integrate with real LLMs:

```python
# Example: Replace simulated generation with LLM
from langchain_openai import ChatOpenAI

llm = ChatOpenAI(model="gpt-4")

def generation_node(state):
    response = llm.invoke(state["prompt"])
    return {"response": response.content}
```

## 💡 Tips for Production

1. **Error Handling**: Add try-except blocks in node functions
2. **Logging**: Implement proper logging instead of print statements
3. **Persistence**: Use LangGraph checkpointers for state persistence
4. **Monitoring**: Add metrics and observability
5. **Testing**: Write unit tests for node functions
6. **Configuration**: Use environment variables for settings

## 🐛 Troubleshooting

**Import Errors:**
```bash
pip install --upgrade langgraph langchain
```

**State Type Errors:**
Ensure all state updates return complete dictionaries with required fields.

**Routing Issues:**
Check that conditional routing functions return valid node names.

## 📄 License

These examples are provided as educational resources. Feel free to use and modify for your projects.

## 🙋 Support

For questions about LangGraph:
- [LangGraph Documentation](https://python.langchain.com/docs/langgraph)
- [LangChain Community](https://github.com/langchain-ai/langchain)

## 🔄 Updates

This repository demonstrates core patterns. For latest LangGraph features, check the official documentation.

---

**Happy Building! 🚀**

Each pattern solves specific challenges in agentic AI development. Mix and match these patterns to build sophisticated, production-ready applications.
