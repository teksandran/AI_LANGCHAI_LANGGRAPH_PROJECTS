# Modern AI Agent Frameworks

A comprehensive implementation of modern AI agent frameworks using LangChain and LangGraph. This repository demonstrates 10 different agent patterns across five major categories.

## Overview

Modern AI agents have evolved into sophisticated systems that can reason, reflect, plan, and coordinate. This project implements the most important agent frameworks:

### 1. Core Reasoning Agents
Agents that focus on reasoning and action patterns.

- **ReAct Agent** ([react_agent.py](core_reasoning/react_agent.py))
  - Combines Reasoning and Acting in an iterative loop
  - Agent thinks, acts, observes, and repeats until task completion
  - Best for: Interactive problem-solving with tool usage

- **Self-Ask Agent** ([self_ask_agent.py](core_reasoning/self_ask_agent.py))
  - Decomposes complex questions into simpler sub-questions
  - Answers sub-questions sequentially to build final answer
  - Best for: Multi-step reasoning and complex question answering

- **Plan-Execute Agent** ([plan_execute_agent.py](core_reasoning/plan_execute_agent.py))
  - Creates a complete plan first, then executes step-by-step
  - Separates planning from execution
  - Best for: Structured tasks with clear sequences

### 2. Reflective / Evaluative Agents
Agents that improve through self-reflection and critique.

- **Reflection Agent** ([reflection_agent.py](reflective/reflection_agent.py))
  - Generates response, reflects on it, then improves iteratively
  - Single agent acts as both generator and reflector
  - Best for: Content quality improvement and iterative refinement

- **Critic Agent** ([critic_agent.py](reflective/critic_agent.py))
  - Separate generator and critic agents
  - Critic evaluates and scores generator's output
  - Best for: High-quality content with objective evaluation

- **Reflexion Agent** ([reflexion_agent.py](reflective/reflexion_agent.py))
  - Learns from failures using episodic memory
  - Maintains history of attempts and reflections
  - Best for: Trial-and-error tasks and learning from mistakes

### 3. Goal / Planning Agents
Agents that work with explicit goals and structured planning.

- **Goal-Driven Agent** ([goal_driven_agent.py](goal_planning/goal_driven_agent.py))
  - Maintains hierarchical goal structures
  - Works through dependencies systematically
  - Best for: Complex projects with interdependent tasks

- **Tree of Thought Agent** ([tree_of_thought_agent.py](goal_planning/tree_of_thought_agent.py))
  - Explores multiple reasoning paths simultaneously
  - Evaluates and selects best path through tree search
  - Best for: Problems requiring exploration of alternatives

### 4. Orchestration / Multi-Agent Systems
Systems that coordinate multiple specialized agents.

- **Supervisor Agent** ([supervisor_agent.py](orchestration/supervisor_agent.py))
  - Supervisor coordinates specialized worker agents
  - Dynamic task allocation based on requirements
  - Best for: Complex tasks requiring diverse skills

- **Router Agent** ([router_agent.py](orchestration/router_agent.py))
  - Routes tasks to appropriate specialist agents
  - Classification-based agent selection
  - Best for: Diverse task types with clear specializations

- **Human-in-the-Loop (HITL) Agent** ([hitl_agent.py](orchestration/hitl_agent.py))
  - Seeks human approval at critical decision points
  - Interactive workflow with human verification
  - Best for: High-stakes decisions and quality assurance

## Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd AgentFramework
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Set up environment variables:
```bash
cp .env.example .env
# Edit .env and add your API keys
```

Required API keys:
- `OPENAI_API_KEY`: OpenAI API key for LLM access
- `TAVILY_API_KEY`: (Optional) For web search capabilities

## Usage

### Running Individual Agents

Each agent can be run independently to see detailed examples:

```bash
# Core Reasoning
python core_reasoning/react_agent.py
python core_reasoning/self_ask_agent.py
python core_reasoning/plan_execute_agent.py

# Reflective
python reflective/reflection_agent.py
python reflective/critic_agent.py
python reflective/reflexion_agent.py

# Goal/Planning
python goal_planning/goal_driven_agent.py
python goal_planning/tree_of_thought_agent.py

# Orchestration
python orchestration/supervisor_agent.py
python orchestration/router_agent.py
python orchestration/hitl_agent.py
```

### Running All Examples

To see a comprehensive demo of all frameworks:

```bash
python examples/run_all_examples.py
```

### Using in Your Code

Example of using an agent in your application:

```python
from langchain_core.messages import HumanMessage
from core_reasoning.react_agent import create_react_agent

# Create agent
agent = create_react_agent()

# Run agent
result = agent.invoke({
    "messages": [HumanMessage(content="What is 25 * 17 + 100?")],
    "iterations": 0
})

# Access results
print(result["messages"][-1].content)
```

## Project Structure

```
AgentFramework/
├── core_reasoning/          # Core reasoning agents
│   ├── react_agent.py
│   ├── self_ask_agent.py
│   └── plan_execute_agent.py
├── reflective/              # Reflective agents
│   ├── reflection_agent.py
│   ├── critic_agent.py
│   └── reflexion_agent.py
├── goal_planning/           # Goal and planning agents
│   ├── goal_driven_agent.py
│   └── tree_of_thought_agent.py
├── orchestration/           # Multi-agent systems
│   ├── supervisor_agent.py
│   ├── router_agent.py
│   └── hitl_agent.py
├── examples/                # Example scripts
│   └── run_all_examples.py
├── requirements.txt         # Python dependencies
├── .env.example            # Environment variables template
└── README.md               # This file
```

## Agent Selection Guide

Choose the right agent for your use case:

| Use Case | Recommended Agent |
|----------|------------------|
| Interactive problem-solving with tools | ReAct |
| Complex multi-part questions | Self-Ask |
| Structured task execution | Plan-Execute |
| Content quality improvement | Reflection or Critic |
| Learning from trial and error | Reflexion |
| Managing complex project dependencies | Goal-Driven |
| Exploring multiple solution approaches | Tree of Thought |
| Tasks requiring multiple skills | Supervisor |
| Routing diverse task types | Router |
| Critical decisions needing approval | HITL |

## Key Features

- **LangGraph-based**: All agents use LangGraph for state management and control flow
- **Modular Design**: Each agent is self-contained and reusable
- **Comprehensive Examples**: Each agent includes runnable examples
- **Production-Ready**: Error handling, iteration limits, and safeguards included
- **Well-Documented**: Clear documentation and inline comments
- **Type-Annotated**: Full type hints for better IDE support

## Architecture

All agents follow a consistent pattern:

1. **State Definition**: TypedDict defining agent state
2. **Node Functions**: Functions for each step in the agent workflow
3. **Graph Construction**: LangGraph StateGraph connecting nodes
4. **Compilation**: Compiled graph ready for execution

### Common State Pattern

```python
class AgentState(TypedDict):
    messages: Annotated[Sequence[BaseMessage], operator.add]
    # Agent-specific state fields
    iteration: int
```

## Advanced Usage

### Customizing Agents

You can customize agents by modifying:

- **LLM Model**: Change the model in each agent
- **Temperature**: Adjust creativity vs. consistency
- **Iteration Limits**: Modify max_iterations parameters
- **Tools**: Add custom tools to ReAct agents
- **Workers**: Add specialized workers to multi-agent systems

### Combining Agents

Agents can be combined for more powerful systems:

```python
# Example: Router that uses ReAct agents as specialists
# Or: Supervisor coordinating multiple Reflection agents
```

## Best Practices

1. **Set Iteration Limits**: Prevent infinite loops with max_iterations
2. **Monitor Token Usage**: LLMs have token limits and costs
3. **Handle Errors**: Implement try-catch around agent invocations
4. **Log Conversations**: Save message history for debugging
5. **Test Incrementally**: Start with simple tasks, increase complexity
6. **Use Type Hints**: Leverage TypedDict for better code quality

## Troubleshooting

### Common Issues

**API Key Errors**
```bash
# Ensure your .env file has the correct API key
export OPENAI_API_KEY='your-key-here'
```

**Import Errors**
```bash
# Reinstall dependencies
pip install -r requirements.txt --upgrade
```

**Timeout Issues**
- Reduce iteration limits
- Use faster models (gpt-4o-mini instead of gpt-4)
- Simplify complex tasks

## Performance Considerations

- **Model Selection**: gpt-4o-mini is faster and cheaper than gpt-4
- **Caching**: Implement response caching for repeated queries
- **Parallel Execution**: Use LangGraph's parallel node execution
- **Streaming**: Enable streaming for long-running agents

## Contributing

Contributions welcome! Areas for improvement:

- Additional agent patterns (AutoGPT, BabyAGI, etc.)
- Integration with more tools and APIs
- Performance optimizations
- Additional examples and use cases
- Documentation improvements

## License

MIT License - See LICENSE file for details

## Resources

- [LangChain Documentation](https://python.langchain.com/)
- [LangGraph Documentation](https://langchain-ai.github.io/langgraph/)
- [OpenAI API Reference](https://platform.openai.com/docs/api-reference)

## Agent Framework Comparison

| Framework | Complexity | Iterations | Best For |
|-----------|-----------|------------|----------|
| ReAct | Medium | Variable | Tool usage |
| Self-Ask | Low | Linear | Question decomposition |
| Plan-Execute | Medium | Fixed | Structured tasks |
| Reflection | Low | Fixed | Quality improvement |
| Critic | Medium | Variable | Objective evaluation |
| Reflexion | High | Variable | Learning tasks |
| Goal-Driven | High | Variable | Complex projects |
| Tree of Thought | High | Exponential | Solution exploration |
| Supervisor | High | Variable | Multi-skill tasks |
| Router | Low | Single | Task classification |
| HITL | Medium | Variable | Critical decisions |

## Version History

- **v1.0.0** (2025-01-27): Initial release with all 10 agent frameworks

## Support

For issues, questions, or suggestions:
- Open an issue on GitHub
- Check existing documentation
- Review example code

---

**Happy Agent Building!** 🤖
