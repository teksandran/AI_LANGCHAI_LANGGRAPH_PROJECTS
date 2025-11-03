# Prompting Framework Examples - LangChain & LangGraph

This repository contains comprehensive, working examples of three fundamental prompting frameworks implemented with LangChain and LangGraph:

1. **Zero-shot / Few-shot Prompting**
2. **Chain-of-Thought (CoT)**
3. **ReAct (Reason + Act)**

## Overview

### 1. Zero-shot / Few-shot Prompting
Demonstrates how to guide LLM behavior with or without examples.

- **Zero-shot**: Direct prompting without examples - the model relies on its pre-training
- **Few-shot**: Providing examples to guide the model's output format and style
- **Dynamic Few-shot**: Automatically selecting the most relevant examples based on similarity

### 2. Chain-of-Thought (CoT)
Shows how to elicit step-by-step reasoning from LLMs for complex tasks.

- **Basic CoT**: Simple "let's think step by step" prompting
- **Few-shot CoT**: Providing examples with reasoning steps (most effective)
- **Structured CoT**: Using specific formats for reasoning
- **Self-consistency CoT**: Multiple reasoning paths for improved accuracy

### 3. ReAct (Reason + Act)
Combines reasoning with action-taking capabilities using LangGraph.

- **Reasoning**: The agent thinks about what to do next
- **Acting**: The agent uses tools or provides answers
- **Observing**: The agent sees the results and continues
- Full agent loop with tools: calculator, knowledge base search, weather, etc.

## Installation

### Prerequisites
- Python 3.8 or higher
- OpenAI API key

### Setup

1. **Clone or navigate to this directory**

2. **Create a virtual environment** (recommended)
   ```bash
   python -m venv venv

   # On Windows
   venv\Scripts\activate

   # On macOS/Linux
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up your OpenAI API key**

   Create a `.env` file in this directory:
   ```bash
   OPENAI_API_KEY=your-api-key-here
   ```

   Or set it as an environment variable:
   ```bash
   # Windows
   set OPENAI_API_KEY=your-api-key-here

   # macOS/Linux
   export OPENAI_API_KEY=your-api-key-here
   ```

## Usage

### Run Individual Examples

Each file can be run independently:

```bash
# Zero-shot and Few-shot examples
python 1_zero_shot_few_shot.py

# Chain-of-Thought examples
python 2_chain_of_thought.py

# ReAct agent examples
python 3_react_agent.py
```

### Example Output

#### Zero-shot / Few-shot Prompting
```
🚀 ZERO-SHOT AND FEW-SHOT PROMPTING EXAMPLES

============================================================
ZERO-SHOT PROMPTING
============================================================

Example 1 - Sentiment Analysis:
Result: Positive

Example 2 - Translation:
Result: Bonjour, comment allez-vous aujourd'hui?

...
```

#### Chain-of-Thought
```
🧠 CHAIN-OF-THOUGHT PROMPTING EXAMPLES

============================================================
BASIC CHAIN-OF-THOUGHT (Zero-Shot CoT)
============================================================

Example 1 - Math Problem:
Question: If a store has 15 apples and sells 40% of them...
Answer:
Step 1: Calculate apples sold...
Step 2: Calculate remaining apples...
...
```

#### ReAct Agent
```
🤖 ReAct AGENT EXAMPLES (Reasoning + Acting)

======================================================================
QUERY 1: What is 15 multiplied by 23, and then add 47 to the result?
======================================================================

REASONING AND ACTION TRACE:
----------------------------------------------------------------------

👤 USER: What is 15 multiplied by 23, and then add 47 to the result?

🤖 AGENT REASONING:
Thought: To answer this question, I need to first calculate 15 * 23...

⚡ ACTIONS TAKEN:
  - Tool: calculator
    Arguments: {'expression': '15 * 23'}

👁️ OBSERVATION:
  345

...
```

## File Structure

```
PromptingFrameWork/
│
├── 1_zero_shot_few_shot.py    # Zero-shot and Few-shot examples
├── 2_chain_of_thought.py      # Chain-of-Thought examples
├── 3_react_agent.py            # ReAct agent with LangGraph
├── requirements.txt            # Python dependencies
├── README.md                   # This file
└── .env                        # Your API keys (create this)
```

## Key Concepts

### Zero-shot vs Few-shot

**Zero-shot** is best when:
- The task is simple and well-understood
- You want quick responses
- The model already knows how to handle the task

**Few-shot** is best when:
- You need specific output formats
- The task is domain-specific
- You want consistent styling

### Chain-of-Thought

**CoT** improves performance on:
- Mathematical reasoning
- Logical deduction
- Multi-step problems
- Complex decision-making

**Tips for CoT:**
- Use "Let's think step by step" for zero-shot CoT
- Provide examples with reasoning for few-shot CoT (most effective)
- Structure your reasoning process explicitly
- Use self-consistency for critical tasks

### ReAct Framework

**ReAct** combines:
- **Reasoning**: Chain-of-Thought style thinking
- **Acting**: Using tools and taking actions
- **Observation**: Learning from action results

**Benefits:**
- More interpretable agent behavior
- Better task planning
- Reduced hallucination (tools provide facts)
- Can handle complex, multi-step tasks

## Customization

### Adding New Tools to ReAct Agent

Edit [3_react_agent.py](3_react_agent.py) and add your tool:

```python
@tool
def my_custom_tool(input: str) -> str:
    """
    Description of what your tool does.

    Args:
        input: Description of input parameter

    Returns:
        Description of return value
    """
    # Your tool implementation
    return "result"

# Add to tools list
tools = [calculator, search_knowledge_base, my_custom_tool]
```

### Modifying Few-shot Examples

Edit the `examples` list in [1_zero_shot_few_shot.py](1_zero_shot_few_shot.py):

```python
examples = [
    {
        "input": "your input example",
        "output": "your output example"
    },
    # Add more examples...
]
```

### Customizing CoT Structure

Modify the system message in [2_chain_of_thought.py](2_chain_of_thought.py) to change the reasoning structure:

```python
("system", """You are an expert problem solver. Follow this structure:
1. YOUR CUSTOM STEP 1
2. YOUR CUSTOM STEP 2
3. YOUR CUSTOM STEP 3
...""")
```

## Troubleshooting

### Common Issues

**"No module named 'langchain'"**
- Solution: Run `pip install -r requirements.txt`

**"OpenAI API key not found"**
- Solution: Create a `.env` file with `OPENAI_API_KEY=your-key`
- Or set the environment variable

**"Rate limit exceeded"**
- Solution: Wait a moment and try again, or check your OpenAI API usage limits

**"Model not found"**
- Solution: Ensure you have access to GPT-3.5-turbo or update the model name in the code

### API Costs

These examples use GPT-3.5-turbo by default, which is cost-effective:
- Approximately $0.0015 per 1000 input tokens
- Approximately $0.002 per 1000 output tokens

Running all examples should cost less than $0.10.

To use GPT-4 (more capable, higher cost), change:
```python
llm = ChatOpenAI(model="gpt-4")
```

## Advanced Topics

### Interactive ReAct Agent

Uncomment the interactive mode in [3_react_agent.py](3_react_agent.py):

```python
if __name__ == "__main__":
    # Comment out run_react_example()
    # Uncomment this:
    interactive_react_agent()
```

Then run:
```bash
python 3_react_agent.py
```

### Combining Techniques

You can combine these frameworks:
- **Few-shot + CoT**: Provide examples with reasoning steps (shown in the CoT file)
- **CoT + ReAct**: The ReAct agent uses CoT-style reasoning before acting
- **Dynamic Few-shot + ReAct**: Select relevant examples for agent prompts

## Resources

### Documentation
- [LangChain Documentation](https://python.langchain.com/)
- [LangGraph Documentation](https://langchain-ai.github.io/langgraph/)
- [OpenAI API Documentation](https://platform.openai.com/docs/)

### Research Papers
- **Chain-of-Thought Prompting**: [Wei et al. 2022](https://arxiv.org/abs/2201.11903)
- **ReAct**: [Yao et al. 2022](https://arxiv.org/abs/2210.03629)
- **Self-Consistency**: [Wang et al. 2022](https://arxiv.org/abs/2203.11171)

### Related Concepts
- **Zero-shot CoT**: "Let's think step by step" - simple yet effective
- **Tree of Thoughts**: Extension of CoT with branching reasoning
- **Plan-and-Solve**: Structured planning before execution
- **Self-Ask**: Agent asks itself questions to break down problems

## Contributing

Feel free to extend these examples with:
- Additional prompting techniques (Tree of Thoughts, Self-Ask, etc.)
- More complex tools for the ReAct agent
- Integration with other LLM providers (Anthropic, Cohere, etc.)
- Real-world use cases and applications

## License

This code is provided as educational examples. Feel free to use and modify for your projects.

## Questions or Issues?

If you encounter any problems or have questions:
1. Check the troubleshooting section above
2. Review the code comments for detailed explanations
3. Consult the LangChain/LangGraph documentation
4. Check your OpenAI API key and usage limits

---

**Happy prompting!** 🚀
