# LangGraph Workflow Types - Complete Implementation

A comprehensive demonstration of five different workflow control patterns using LangGraph. Each implementation is fully functional and demonstrates real-world use cases.

## Overview

This project showcases the following workflow types:

1. **Sequential/Linear** - Simple linear flow execution
2. **Branching/Router** - Conditional routing based on state
3. **Event-Driven** - Event-based architecture with parallel processing
4. **Graph-Based** - Complex graphs with cycles and multiple paths
5. **State-Machine/ConditionalEdge** - Finite state machine with transitions

## Project Structure

```
WorkflowTypesAll/
├── sequential_workflow.py       # Sequential/Linear workflow
├── branching_workflow.py        # Branching/Router workflow
├── event_driven_workflow.py     # Event-Driven workflow
├── graph_based_workflow.py      # Graph-Based workflow
├── state_machine_workflow.py    # State-Machine workflow
├── main.py                      # Interactive demo runner
├── requirements.txt             # Python dependencies
├── .env.example                 # Environment variables template
└── README.md                    # This file
```

## Installation

### 1. Clone or navigate to the project directory

```bash
cd WorkflowTypesAll
```

### 2. Create a virtual environment (recommended)

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Set up environment variables (optional)

```bash
# Copy the example file
cp .env.example .env

# Edit .env and add your OpenAI API key if needed
# (Only required if you extend the workflows to use LLMs)
```

## Usage

### Interactive Demo

Run the main demo application for an interactive experience:

```bash
python main.py
```

This will display a menu where you can:
- Run individual workflow demonstrations
- See detailed explanations of each pattern
- Run all workflows in sequence

### Individual Workflows

You can also run each workflow independently:

#### 1. Sequential/Linear Workflow

```bash
python sequential_workflow.py
```

**What it does:** Processes text through a linear sequence of transformations.

**Use cases:**
- Data ETL pipelines
- Document processing
- Multi-step calculations

#### 2. Branching/Router Workflow

```bash
python branching_workflow.py
```

**What it does:** Routes execution to different paths based on input conditions.

**Use cases:**
- Customer support routing
- Content categorization
- Request handling based on priority

#### 3. Event-Driven Workflow

```bash
python event_driven_workflow.py
```

**What it does:** Processes events through specialized handlers in parallel.

**Use cases:**
- Real-time monitoring systems
- Event stream processing
- Microservices orchestration

#### 4. Graph-Based Workflow

```bash
python graph_based_workflow.py
```

**What it does:** Implements a complex graph with cycles, simulating content moderation.

**Use cases:**
- Content moderation pipelines
- Approval workflows with review loops
- Multi-stage validation systems

#### 5. State-Machine/ConditionalEdge Workflow

```bash
python state_machine_workflow.py
```

**What it does:** Implements a finite state machine for order processing.

**Use cases:**
- Order processing systems
- Workflow automation
- Business process management

## Workflow Details

### 1. Sequential/Linear Workflow

```
Input → Step1 → Step2 → Step3 → Finalize → Output
```

**Key Features:**
- Simple linear execution
- Each step processes and transforms data
- No branching or loops
- Predictable execution path

**Example Flow:**
```
Input: "hello world"
  ↓
Step 1: Convert to uppercase → "HELLO WORLD"
  ↓
Step 2: Add prefix → "PROCESSED: HELLO WORLD"
  ↓
Step 3: Add metadata → "PROCESSED: HELLO WORLD [COMPLETED]"
  ↓
Output: "PROCESSED: HELLO WORLD [COMPLETED]"
```

### 2. Branching/Router Workflow

```
            ┌─→ Negative Path
            │
Input → Categorize ─┼─→ Zero Path
            │
            ├─→ Small Positive Path
            │
            └─→ Large Positive Path
                    ↓
              All paths converge
                    ↓
                Summarize
```

**Key Features:**
- Conditional routing based on state
- Multiple execution paths
- Single entry, single exit (paths converge)
- Dynamic path selection

**Example Branches:**
- `input < 0` → Negative processing
- `input == 0` → Zero processing
- `0 < input ≤ 10` → Small positive processing
- `input > 10` → Large positive processing

### 3. Event-Driven Workflow

```
Events → Dispatcher → Filter → ┌─→ User Event Processor
                                ├─→ System Event Processor
                                └─→ Data Event Processor
                                        ↓
                                   Aggregator
```

**Key Features:**
- Event-based architecture
- Parallel event processing
- Event filtering and routing
- Aggregated results

**Event Types:**
- User actions (login, purchase, etc.)
- System events (health checks, alerts)
- Data updates (entity changes)

### 4. Graph-Based Workflow

```
                    ┌──────────────┐
                    ↓              │
Input → Analyze → Safety ─→ Quality ─→ Review ─┘
            │         │        │          ↓
            │         │        └────→ Enrich → Approve
            │         │
            │         └────────────→ Reject
```

**Key Features:**
- Complex graph structure
- Cycles and loops (review process)
- Multiple decision points
- Converging and diverging paths

**States:**
- Analyze content type
- Safety check (approve/reject)
- Quality evaluation
- Human review loop (can cycle)
- Content enrichment
- Final approval/rejection

### 5. State-Machine/ConditionalEdge Workflow

```
Received → Validate ──→ Payment ←──┐
              │           │         │
              ↓           ↓         │
           Failed    Inventory  Retry
                         │
                         ↓
                    Prepare → Ship
```

**Key Features:**
- Finite state machine
- Complex state transitions
- Retry logic with limits
- Multiple terminal states

**States:**
- ORDER_RECEIVED
- VALIDATING
- PAYMENT_VERIFICATION
- RETRY_PAYMENT (can loop)
- INVENTORY_CHECK
- PREPARING_SHIPMENT
- SHIPPED (success terminal)
- FAILED (failure terminal)

## Advanced Usage

### Customizing Workflows

Each workflow can be customized by modifying the state structure and node functions.

**Example: Extending Sequential Workflow**

```python
from sequential_workflow import create_sequential_workflow, SequentialState

# Add a new step
def step4_custom(state: SequentialState) -> SequentialState:
    state["custom_field"] = "custom value"
    return state

# Modify the workflow
workflow = create_sequential_workflow()
workflow.add_node("custom_step", step4_custom)
workflow.add_edge("step3", "custom_step")
```

### Combining Workflows

You can combine multiple workflow patterns:

```python
# Example: Event-driven workflow with branching
def create_hybrid_workflow():
    workflow = StateGraph(HybridState)

    # Event dispatcher (event-driven)
    workflow.add_node("dispatcher", event_dispatcher)

    # Branching based on event type
    workflow.add_conditional_edges(
        "dispatcher",
        route_by_event_type,
        {
            "user": "user_pipeline",
            "system": "system_pipeline"
        }
    )

    return workflow.compile()
```

## Comparison Matrix

| Feature | Sequential | Branching | Event-Driven | Graph-Based | State-Machine |
|---------|------------|-----------|--------------|-------------|---------------|
| Complexity | Low | Medium | Medium | High | High |
| Loops/Cycles | No | No | No | Yes | Yes |
| Parallel Execution | No | No | Yes | Partial | No |
| Conditional Logic | No | Yes | Yes | Yes | Yes |
| State History | No | No | Optional | Optional | Yes |
| Best For | Simple pipelines | Decision trees | Event processing | Complex flows | Process automation |

## Real-World Applications

### Sequential Workflow
- ETL data pipelines
- Document generation
- Report creation
- File processing

### Branching Workflow
- Customer support ticket routing
- Content type handling
- Priority-based processing
- A/B testing flows

### Event-Driven Workflow
- Real-time analytics
- IoT sensor processing
- Log aggregation
- Webhook handling

### Graph-Based Workflow
- Content moderation
- Approval workflows
- Multi-stage validation
- Feedback loops

### State-Machine Workflow
- Order fulfillment
- User onboarding
- Application workflows
- Process orchestration

## Performance Considerations

1. **Sequential**: Fastest for simple linear tasks
2. **Branching**: Efficient for decision trees
3. **Event-Driven**: Best for parallel processing
4. **Graph-Based**: Resource-intensive due to complexity
5. **State-Machine**: Moderate overhead for state tracking

## Testing

Each workflow includes example usage in its `__main__` block:

```bash
# Run individual workflow tests
python sequential_workflow.py
python branching_workflow.py
python event_driven_workflow.py
python graph_based_workflow.py
python state_machine_workflow.py
```

## Extending the Project

### Adding LLM Integration

To integrate LLMs into the workflows:

```python
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage

def llm_node(state: YourState) -> YourState:
    llm = ChatOpenAI(model="gpt-4")
    response = llm.invoke([HumanMessage(content=state["input"])])
    state["output"] = response.content
    return state
```

### Adding Persistence

Use LangGraph's checkpointing for state persistence:

```python
from langgraph.checkpoint.sqlite import SqliteSaver

memory = SqliteSaver.from_conn_string(":memory:")
app = workflow.compile(checkpointer=memory)
```

## Troubleshooting

### Common Issues

1. **Import Errors**: Ensure all dependencies are installed
   ```bash
   pip install -r requirements.txt
   ```

2. **Module Not Found**: Run from the project directory
   ```bash
   cd WorkflowTypesAll
   python main.py
   ```

3. **Type Errors**: Ensure you're using Python 3.9+
   ```bash
   python --version
   ```

## Contributing

Feel free to extend these workflows or add new patterns:

1. Fork the repository
2. Create a new workflow file
3. Add to `main.py` menu
4. Update README with documentation
5. Submit a pull request

## Resources

- [LangGraph Documentation](https://python.langchain.com/docs/langgraph)
- [LangChain Documentation](https://python.langchain.com/)
- [Workflow Patterns](https://www.workflowpatterns.com/)

## License

This project is open source and available for educational purposes.

## Author

Created as a comprehensive demonstration of LangGraph workflow patterns.

## Version

1.0.0 - Initial release with all five workflow types

---

**Happy Learning! 🚀**

For questions or suggestions, please open an issue or contribute to the project.
