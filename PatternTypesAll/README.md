# LangChain & LangGraph Pattern Types

A comprehensive collection of workable implementations for common LangChain and LangGraph agentic patterns.

## Patterns Included

### 1. ReAct (Reason + Act)
**File**: `react_pattern.py`

An agent that reasons about what action to take and then executes it iteratively. The agent follows a thought-action-observation loop until it reaches a conclusion.

**Features**:
- Tool integration (Calculator, Weather, Wikipedia)
- Iterative reasoning and action execution
- Handles parsing errors gracefully

**Use Case**: Best for tasks requiring sequential tool usage with reasoning at each step.

```python
from react_pattern import run_react_agent

result = run_react_agent("What is the weather in New York?")
```

---

### 2. Plan-and-Execute
**File**: `plan_execute_pattern.py`

First creates a comprehensive plan, then executes each step sequentially. Separates planning from execution for better control.

**Features**:
- Automated task breakdown
- Step-by-step execution
- Context management across steps
- Multiple tool support

**Use Case**: Complex tasks that benefit from upfront planning before execution.

```python
from plan_execute_pattern import PlanExecuteAgent

agent = PlanExecuteAgent()
result = agent.run("Research electric vehicles and create a summary")
```

---

### 3. Self-Reflection
**File**: `self_reflection_pattern.py`

Generates output, critiques it, and iteratively improves based on self-evaluation. Continues until quality threshold is met or max iterations reached.

**Features**:
- Quality scoring (0-10 scale)
- Structured critique (strengths, weaknesses, suggestions)
- Iterative improvement
- Configurable quality thresholds

**Use Case**: Tasks requiring high-quality output with self-improvement capabilities.

```python
from self_reflection_pattern import SelfReflectionAgent

agent = SelfReflectionAgent(max_iterations=3)
result = agent.run("Write a marketing email", quality_threshold=8)
```

---

### 4. Tree-of-Thought
**File**: `tree_of_thought_pattern.py`

Explores multiple reasoning paths simultaneously by building a tree of possible thoughts, evaluates each path, and selects the best one.

**Features**:
- Multi-branch exploration
- Path evaluation and scoring
- Best path selection
- Configurable depth and branching factor

**Use Case**: Complex problem-solving requiring exploration of multiple approaches.

```python
from tree_of_thought_pattern import TreeOfThoughtAgent

agent = TreeOfThoughtAgent(max_depth=2, branches_per_node=3)
result = agent.run("How can a business improve online presence?")
```

---

### 5. Multi-Agent (A2A)
**File**: `multi_agent_pattern.py`

Multiple specialized agents collaborate to solve complex tasks. Each agent has specific expertise and can be orchestrated via workflows or auto-routing.

**Features**:
- Predefined agent roles (Researcher, Analyst, Writer, Critic, Planner)
- Auto-routing based on task
- Workflow orchestration
- Agent-to-agent communication

**Use Case**: Complex projects requiring diverse expertise and collaboration.

```python
from multi_agent_pattern import MultiAgentSystem

system = MultiAgentSystem()

# Auto-routing
result = system.run("Analyze remote work benefits")

# Or use predefined workflow
workflow = [
    {"agent": "Researcher", "task": "Research topic"},
    {"agent": "Analyst", "task": "Analyze findings"},
    {"agent": "Writer", "task": "Create summary"}
]
result = system.run("Research task", workflow=workflow)
```

---

### 6. HITL (Human-in-the-Loop)
**File**: `hitl_pattern.py`

Involves humans at critical decision points. Agent identifies steps requiring human input or approval and requests it at appropriate times.

**Features**:
- Automatic identification of decision points
- Human input requests
- Approval workflows
- Interaction history tracking
- Customizable input callbacks

**Use Case**: Sensitive tasks requiring human oversight and decision-making.

```python
from hitl_pattern import HITLAgent

agent = HITLAgent(auto_approve=False)
result = agent.run("Create a marketing plan for product launch")
```

---

## Setup

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Set OpenAI API Key

Create a `.env` file or set environment variable:

```bash
# .env file
OPENAI_API_KEY=your-api-key-here
```

Or export directly:

```bash
export OPENAI_API_KEY='your-api-key-here'  # Linux/Mac
set OPENAI_API_KEY=your-api-key-here       # Windows
```

### 3. Run Examples

Each file can be run independently:

```bash
python react_pattern.py
python plan_execute_pattern.py
python self_reflection_pattern.py
python tree_of_thought_pattern.py
python multi_agent_pattern.py
python hitl_pattern.py
```

---

## Pattern Comparison

| Pattern | Best For | Complexity | Human Involvement |
|---------|----------|------------|-------------------|
| **ReAct** | Sequential tool usage | Low | None |
| **Plan-and-Execute** | Structured multi-step tasks | Medium | None |
| **Self-Reflection** | Quality-focused output | Medium | None |
| **Tree-of-Thought** | Exploring multiple solutions | High | None |
| **Multi-Agent** | Complex collaborative tasks | High | None |
| **HITL** | Decision-critical tasks | Medium | Required |

---

## Customization

### Adding Custom Tools (ReAct)

```python
from langchain.tools import Tool

custom_tool = Tool(
    name="CustomTool",
    func=your_function,
    description="Description for the LLM"
)

tools.append(custom_tool)
```

### Creating Custom Agents (Multi-Agent)

```python
from multi_agent_pattern import Agent

custom_agent = Agent(
    name="CustomAgent",
    role="Custom Role",
    expertise="Specific expertise area",
    api_key=api_key
)

system.orchestrator.add_agent(custom_agent)
```

### Custom Quality Criteria (Self-Reflection)

Modify the reflection prompt in `self_reflection_pattern.py` to include your specific quality criteria.

---

## Architecture Overview

```
┌─────────────────────────────────────────────────────────┐
│                    Pattern Selection                     │
│  (Choose based on task requirements and constraints)     │
└─────────────────────────────────────────────────────────┘
                            │
        ┌───────────────────┼───────────────────┐
        │                   │                   │
    ┌───▼───┐         ┌────▼────┐        ┌────▼────┐
    │ ReAct │         │  Plan & │        │  Tree   │
    │       │         │ Execute │        │   of    │
    └───────┘         └─────────┘        │ Thought │
                                          └─────────┘
        │                   │                   │
        └───────────────────┼───────────────────┘
                            │
                    ┌───────▼────────┐
                    │  Self-Reflect  │
                    │   (Optional)   │
                    └───────┬────────┘
                            │
                ┌───────────┼───────────┐
                │                       │
        ┌───────▼────────┐      ┌──────▼──────┐
        │  Multi-Agent   │      │    HITL     │
        │ (Collaborative)│      │  (Human)    │
        └────────────────┘      └─────────────┘
```

---

## Best Practices

1. **Start Simple**: Begin with ReAct or Plan-and-Execute before moving to complex patterns
2. **Chain Patterns**: Combine patterns (e.g., Tree-of-Thought + Self-Reflection)
3. **Monitor Costs**: LLM calls can add up, especially with Tree-of-Thought and Multi-Agent
4. **Error Handling**: Always implement try-except blocks for production use
5. **Prompt Engineering**: Customize prompts for your specific domain
6. **Testing**: Test with various inputs to ensure robustness
7. **Human Oversight**: Use HITL for critical decisions

---

## Troubleshooting

### API Key Issues
```
Error: OpenAI API key not found
```
**Solution**: Set the `OPENAI_API_KEY` environment variable

### Import Errors
```
ModuleNotFoundError: No module named 'langchain'
```
**Solution**: Run `pip install -r requirements.txt`

### Rate Limiting
```
Error: Rate limit exceeded
```
**Solution**: Add delays between requests or upgrade API plan

---

## Advanced Usage

### Combining Patterns

```python
# Use Tree-of-Thought for exploration, then Self-Reflection for refinement
from tree_of_thought_pattern import TreeOfThoughtAgent
from self_reflection_pattern import SelfReflectionAgent

# 1. Explore solutions
tot_agent = TreeOfThoughtAgent()
exploration = tot_agent.run("Problem statement")

# 2. Refine best solution
reflection_agent = SelfReflectionAgent()
final = reflection_agent.run(exploration['best_path'][-1])
```

### Async Execution

For better performance with Multi-Agent:

```python
import asyncio

# Implement async versions of agent methods
# See LangChain documentation for async chains
```

---

## Resources

- [LangChain Documentation](https://python.langchain.com/)
- [LangGraph Documentation](https://langchain-ai.github.io/langgraph/)
- [OpenAI API Documentation](https://platform.openai.com/docs/)

---

## License

This code is provided as educational examples. Modify and use as needed for your projects.

---

## Contributing

Feel free to extend these patterns with:
- Additional tools and integrations
- More sophisticated evaluation metrics
- Custom agent types
- Enhanced error handling
- Performance optimizations

---

## Version History

- **v1.0** - Initial implementation of all 6 patterns
- Includes working examples for each pattern
- Compatible with LangChain 0.1.0

---

## Contact & Support

For questions or issues:
1. Check the troubleshooting section
2. Review LangChain documentation
3. Examine the code comments in each file

Each pattern is self-contained and thoroughly commented for easy understanding and modification.
