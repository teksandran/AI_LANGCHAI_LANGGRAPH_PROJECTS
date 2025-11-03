# LangGraph Patterns - Quick Reference Guide

## 🎯 Pattern Selection Guide

### When to Use Each Pattern

```
Need simple state management?
→ StateGraph (01)

Need complex routing/decision trees?
→ ConditionalEdge (02)

Need modular, reusable components?
→ SubGraph (03)

Need agents that use tools?
→ ReActGraph (04)

Need to plan before execution?
→ PlanAndExecuteGraph (05)

Need iterative quality improvement?
→ ReflectionGraph (06)

Need multiple specialized agents?
→ MultiAgentGraph (07)

Need real-time event processing?
→ EventDrivenGraph (08)

Need human approval gates?
→ HumanInLoopGraph (09)

Need dynamic tool selection?
→ ToolOrchestrationGraph (10)

Need conversational memory?
→ MemoryAugmentedGraph (11)

Need quality evaluation?
→ EvaluatorGraph (12)

Need document-grounded answers?
→ RAGGraph (13)

Need hierarchical task management?
→ SupervisorGraph (14)
```

## 📊 Complexity Matrix

```
Simple ────────────────────────────────────────> Complex

StateGraph → ConditionalEdge → SubGraph → ReActGraph
    ↓
HumanInLoop → Reflection → MemoryAugmented
    ↓
EventDriven → Evaluator → ToolOrchestration
    ↓
PlanExecute → RAG → MultiAgent → Supervisor
```

## 🔑 Key Components

### Essential Imports
```python
from typing import TypedDict, Literal
from langgraph.graph import StateGraph, END
```

### State Definition
```python
class MyState(TypedDict):
    input: str
    output: str
    # Add your fields
```

### Node Function
```python
def my_node(state: MyState) -> MyState:
    # Process state
    return {**state, "output": "result"}
```

### Conditional Routing
```python
def route_func(state: MyState) -> Literal["path_a", "path_b"]:
    if condition:
        return "path_a"
    return "path_b"
```

### Graph Construction
```python
workflow = StateGraph(MyState)
workflow.add_node("node_name", node_function)
workflow.set_entry_point("node_name")
workflow.add_edge("from_node", "to_node")
workflow.add_conditional_edges(
    "node_name",
    route_func,
    {"path_a": "node_a", "path_b": "node_b"}
)
app = workflow.compile()
```

## 🎨 Pattern Combinations

### Common Combinations

**RAG + Reflection:**
```
Retrieve docs → Generate → Reflect → Refine → Output
Use: High-quality knowledge-based responses
```

**MultiAgent + Supervisor:**
```
Supervisor → Delegate → Agents → Aggregate → Review
Use: Complex team-based projects
```

**ReAct + ToolOrchestration:**
```
Reason → Select Tools → Execute → Observe → Repeat
Use: Intelligent agent systems
```

**Memory + EventDriven:**
```
Events → Process → Store → Retrieve → Personalize
Use: Stateful reactive systems
```

**PlanExecute + HumanInLoop:**
```
Plan → Execute → Checkpoint → Approve → Continue
Use: Supervised autonomous systems
```

## 🚀 Quick Start Snippets

### Basic Graph
```python
from typing import TypedDict
from langgraph.graph import StateGraph, END

class State(TypedDict):
    message: str

def node_a(state: State) -> State:
    return {**state, "message": "processed"}

workflow = StateGraph(State)
workflow.add_node("a", node_a)
workflow.set_entry_point("a")
workflow.add_edge("a", END)
app = workflow.compile()

result = app.invoke({"message": "hello"})
```

### With Conditional Edge
```python
def router(state: State) -> str:
    return "path_a" if len(state["message"]) > 5 else "path_b"

workflow.add_conditional_edges(
    "node",
    router,
    {"path_a": "node_a", "path_b": "node_b"}
)
```

### With Subgraph
```python
subgraph = StateGraph(SubState)
# ... configure subgraph
compiled_sub = subgraph.compile()

def use_subgraph(state: State) -> State:
    result = compiled_sub.invoke({"sub_field": state["field"]})
    return {**state, "result": result["output"]}
```

## 📈 Scaling Considerations

### For Production

1. **Add Checkpointing:**
```python
from langgraph.checkpoint import MemorySaver
memory = MemorySaver()
app = workflow.compile(checkpointer=memory)
```

2. **Error Handling:**
```python
def safe_node(state: State) -> State:
    try:
        # Your logic
        return {**state, "result": result}
    except Exception as e:
        return {**state, "error": str(e)}
```

3. **Async Support:**
```python
async def async_node(state: State) -> State:
    result = await some_async_operation()
    return {**state, "result": result}
```

## 🔍 Debugging Tips

### Trace Execution
```python
def traced_node(state: State) -> State:
    print(f"Entering node with state: {state}")
    result = process(state)
    print(f"Exiting node with result: {result}")
    return result
```

### Visualize Graph
```python
# Generate Mermaid diagram
print(app.get_graph().draw_mermaid())
```

## 💡 Best Practices

1. **State Design:**
   - Keep state flat when possible
   - Use clear, descriptive field names
   - Include metadata fields (timestamps, ids)

2. **Node Functions:**
   - Keep nodes focused and single-purpose
   - Always return complete state dictionaries
   - Use `{**state, "new_field": value}` pattern

3. **Routing:**
   - Make routing logic explicit and testable
   - Use Literal types for type safety
   - Document routing conditions

4. **Error Handling:**
   - Add error fields to state
   - Create error handler nodes
   - Log failures for debugging

5. **Testing:**
   - Test nodes independently
   - Test routing logic separately
   - Use mock data for integration tests

## 🎓 Learning Resources

- **Start Here:** 01_state_graph.py
- **Core Concepts:** 02_conditional_edge.py, 03_subgraph.py
- **Agent Patterns:** 04_react_graph.py, 07_multi_agent_graph.py
- **Advanced:** 14_supervisor_graph.py, 13_rag_graph.py

## 📞 Common Issues

**Issue: State not updating**
```python
# ❌ Wrong
def node(state):
    state["field"] = "value"
    return state

# ✅ Correct
def node(state):
    return {**state, "field": "value"}
```

**Issue: Routing not working**
```python
# ❌ Wrong - returns undefined node
def route(state):
    return "nonexistent_node"

# ✅ Correct - returns valid node name
def route(state):
    return "valid_node_name"  # Must match add_node name
```

**Issue: Infinite loops**
```python
# ❌ Wrong - no exit condition
workflow.add_edge("a", "a")

# ✅ Correct - conditional exit
workflow.add_conditional_edges(
    "a",
    lambda s: "a" if s["count"] < 10 else END,
    {"a": "a", END: END}
)
```

---

**Quick Tip:** Start simple, test early, iterate often!
