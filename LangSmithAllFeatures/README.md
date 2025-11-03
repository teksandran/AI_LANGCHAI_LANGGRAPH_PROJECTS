# LangSmith All Features - Complete Implementation

A comprehensive implementation of all LangSmith features integrated with LangGraph, demonstrating production-ready patterns for building, monitoring, and evaluating AI agents.

## Table of Contents

- [Overview](#overview)
- [Features Implemented](#features-implemented)
- [Prerequisites](#prerequisites)
- [Installation](#installation)
- [Configuration](#configuration)
- [Usage](#usage)
- [Examples](#examples)
- [LangSmith Dashboard](#langsmith-dashboard)
- [Best Practices](#best-practices)
- [Troubleshooting](#troubleshooting)

## Overview

This project demonstrates all major LangSmith features:

- **Tracing & Observability**: Automatic tracing of LangGraph agent executions
- **Evaluation & Testing**: Dataset creation, evaluation runs, custom evaluators
- **Feedback Collection**: User feedback, annotations, and corrections
- **Monitoring & Debugging**: Error tracking, performance monitoring, filtering
- **Prompt Management**: Versioning, A/B testing, dynamic templates
- **Multi-Agent Systems**: Complex agent workflows with full traceability

## Features Implemented

### 1. Basic Agent with Tracing (`01_basic_agent_with_tracing.py`)
- Simple LangGraph agent with automatic LangSmith tracing
- State management
- Multi-step workflow execution
- Real-time trace visualization

### 2. Evaluation with Datasets (`02_evaluation_with_datasets.py`)
- Creating and managing datasets in LangSmith
- Running evaluations with custom evaluators
- Comparing multiple prompt/model versions
- QA evaluation with correctness metrics

### 3. Feedback and Annotations (`03_feedback_and_annotations.py`)
- Collecting user feedback on runs (ratings, comments)
- Adding annotations to traces
- Multiple feedback dimensions (accuracy, clarity, relevance)
- Correction feedback for model improvement
- Querying and analyzing feedback data

### 4. Monitoring and Debugging (`04_monitoring_and_debugging.py`)
- Error tracking and handling
- Performance monitoring across different complexities
- Custom tags and metadata for filtering
- Run querying with various filters
- Debug workflows with detailed logging

### 5. Prompt Management (`05_prompt_management.py`)
- Prompt versioning and A/B testing
- Dynamic prompts with variables
- Structured prompts (system + user messages)
- Prompt composition for complex scenarios
- Template management

### 6. Advanced Multi-Agent Workflow (`06_advanced_multi_agent.py`)
- Complex multi-agent coordination
- Conditional routing between agents
- Parallel agent execution
- Agent specialization (researcher, analyst, writer)
- Full traceability of agent interactions

## Prerequisites

- Python 3.8+
- OpenAI API key
- LangSmith API key (already configured)

## Installation

1. **Clone or navigate to this directory**

```bash
cd "c:\New Development 2025\AI ML\Agentic AI\_____CodePractice-LangChain-LangGraph_____\LangSmithAllFeatures"
```

2. **Install dependencies**

```bash
pip install -r requirements.txt
```

## Configuration

The project is already configured with your LangSmith API key. The `.env` file contains:

```env
LANGSMITH_API_KEY=your_langsmith_api_key_here
LANGCHAIN_TRACING_V2=true
LANGCHAIN_ENDPOINT=https://api.smith.langchain.com
LANGCHAIN_PROJECT=langsmith-all-features
OPENAI_API_KEY=your_openai_api_key_here
```

**Note**: Your OpenAI API key has been added to the `.env` file. All examples are ready to run.

## Usage

Run any example file directly:

```bash
# Basic agent with tracing
python 01_basic_agent_with_tracing.py

# Evaluation with datasets
python 02_evaluation_with_datasets.py

# Feedback and annotations
python 03_feedback_and_annotations.py

# Monitoring and debugging
python 04_monitoring_and_debugging.py

# Prompt management
python 05_prompt_management.py

# Advanced multi-agent workflow
python 06_advanced_multi_agent.py
```

## Examples

### Example 1: Basic Tracing

```python
from config import *
from langgraph.graph import StateGraph, END
from langsmith import traceable

@traceable(name="my_agent")
def my_agent(input_data):
    # Your agent logic here
    return result

# All executions are automatically traced to LangSmith
result = my_agent("Hello")
```

### Example 2: Running Evaluations

```python
from langsmith import Client
from langsmith.evaluation import evaluate

client = Client()

# Create dataset
dataset = client.create_dataset("my-dataset")

# Run evaluation
results = evaluate(
    my_agent,
    data="my-dataset",
    evaluators=[my_evaluator]
)
```

### Example 3: Collecting Feedback

```python
from langsmith import Client

client = Client()

# Add feedback to a run
client.create_feedback(
    run_id=run_id,
    key="user_rating",
    score=0.9,
    comment="Excellent response!"
)
```

### Example 4: Multi-Agent System

```python
from langgraph.graph import StateGraph, END

workflow = StateGraph(AgentState)

# Add multiple specialized agents
workflow.add_node("researcher", researcher_agent)
workflow.add_node("analyst", analyst_agent)
workflow.add_node("writer", writer_agent)

# Define routing
workflow.add_conditional_edges(...)

app = workflow.compile()
result = app.invoke(initial_state)
```

## LangSmith Dashboard

All traces, evaluations, and feedback are visible in your LangSmith dashboard:

**Project**: `langsmith-all-features`

**Dashboard URL**: https://smith.langchain.com

### What You Can See:

1. **Traces Tab**
   - Complete execution traces for all agents
   - Individual step timing and token usage
   - Input/output for each component
   - Error tracking and stack traces

2. **Datasets Tab**
   - All created datasets
   - Example inputs and expected outputs
   - Dataset versions

3. **Evaluation Tab**
   - Evaluation run results
   - Comparison between different versions
   - Evaluator scores and metrics

4. **Feedback Tab**
   - User ratings and comments
   - Annotations and corrections
   - Feedback trends over time

5. **Playground Tab**
   - Test prompts interactively
   - Compare different models
   - Version control for prompts

## Best Practices

### 1. Use Descriptive Names for Traces

```python
@traceable(name="customer_support_agent_v2")
def my_function():
    pass
```

### 2. Add Metadata and Tags

```python
@traceable(
    name="my_agent",
    tags=["production", "critical"],
    metadata={"version": "1.0", "user_id": "123"}
)
```

### 3. Organize Projects

- Use separate projects for development, staging, and production
- Set `LANGCHAIN_PROJECT` environment variable accordingly

### 4. Create Comprehensive Datasets

- Include edge cases
- Cover various input types
- Add expected outputs for evaluation

### 5. Collect Feedback Systematically

- Multiple feedback dimensions (accuracy, relevance, clarity)
- Include user comments
- Track corrections for model improvement

### 6. Monitor Performance

- Set up alerts for errors
- Track token usage and costs
- Monitor response times

### 7. Version Your Prompts

- Test multiple versions
- Compare performance metrics
- Use A/B testing

## Troubleshooting

### Issue: "OPENAI_API_KEY not found"

**Solution**: Your OpenAI API key is already configured in the `.env` file. If you still see this error, check that the `.env` file is in the same directory as the scripts.

### Issue: "LANGSMITH_API_KEY not found"

**Solution**: Your LangSmith API key is pre-configured in the `.env` file. Make sure you're running scripts from the correct directory.

### Issue: Traces not appearing in dashboard

**Solution**:
1. Verify `LANGCHAIN_TRACING_V2=true` in `.env`
2. Check that you're looking at the correct project: `langsmith-all-features`
3. Wait a few seconds for traces to appear (they're async)

### Issue: Rate limits

**Solution**:
- Add delays between API calls using `time.sleep()`
- Use batch operations when possible
- Monitor your API usage

### Issue: Import errors

**Solution**:
```bash
pip install --upgrade langchain langchain-openai langgraph langsmith
```

## Project Structure

```
LangSmithAllFeatures/
├── .env                              # Environment variables (API keys)
├── config.py                         # Configuration loader
├── requirements.txt                  # Python dependencies
├── README.md                         # This file
├── 01_basic_agent_with_tracing.py   # Basic agent example
├── 02_evaluation_with_datasets.py    # Evaluation examples
├── 03_feedback_and_annotations.py    # Feedback collection
├── 04_monitoring_and_debugging.py    # Monitoring examples
├── 05_prompt_management.py           # Prompt versioning
└── 06_advanced_multi_agent.py        # Multi-agent workflows
```

## Key LangSmith Concepts

### Tracing
- Automatic capture of all LLM calls
- Nested traces for complex workflows
- Input/output logging
- Token usage and timing

### Datasets
- Reusable test sets
- Version control for evaluation data
- Example management

### Evaluation
- Automated testing of agents
- Custom evaluators
- Comparison across versions

### Feedback
- User ratings and comments
- Annotations for debugging
- Corrections for fine-tuning

### Monitoring
- Error tracking
- Performance metrics
- Cost tracking
- Custom tags and filters

## Next Steps

1. **Run the Examples**: Start with `01_basic_agent_with_tracing.py`
2. **Explore Dashboard**: Open LangSmith dashboard and view traces
3. **Create Custom Agents**: Modify examples for your use case
4. **Set Up Evaluations**: Create datasets for your domain
5. **Collect Feedback**: Integrate feedback collection in production
6. **Monitor Production**: Set up monitoring and alerts

## Additional Resources

- [LangSmith Documentation](https://docs.smith.langchain.com/)
- [LangGraph Documentation](https://langchain-ai.github.io/langgraph/)
- [LangChain Documentation](https://python.langchain.com/)

## License

This is a demo project for learning purposes.

## Support

For issues with:
- **LangSmith**: Check [LangSmith docs](https://docs.smith.langchain.com/)
- **LangChain**: Check [LangChain docs](https://python.langchain.com/)
- **This project**: Review the example code and comments

---

**Happy Building! 🚀**

All examples are production-ready patterns that you can adapt for your own AI applications.
