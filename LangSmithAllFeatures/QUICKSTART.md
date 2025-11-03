# Quick Start Guide

Get up and running with LangSmith in 5 minutes!

## Step 1: Install Dependencies

```bash
cd "c:\New Development 2025\AI ML\Agentic AI\_____CodePractice-LangChain-LangGraph_____\LangSmithAllFeatures"
pip install -r requirements.txt
```

## Step 2: Verify Configuration

Your API keys are already configured! The `.env` file contains:
- ✅ LangSmith API Key
- ✅ OpenAI API Key
- ✅ Tracing enabled

## Step 3: Run Your First Example

Start with the complete example that demonstrates everything:

```bash
python 07_complete_example.py
```

This will:
1. Process customer support queries
2. Create traces in LangSmith
3. Collect feedback
4. Run evaluations
5. Show you everything in action!

## Step 4: View in LangSmith Dashboard

1. Go to: https://smith.langchain.com
2. Navigate to project: `langsmith-all-features`
3. Click on the "Traces" tab
4. You'll see all your agent executions with complete details!

## What to Try Next

### Learn Each Feature (5-10 min each)

```bash
# Basic tracing
python 01_basic_agent_with_tracing.py

# Evaluation & datasets
python 02_evaluation_with_datasets.py

# Feedback collection
python 03_feedback_and_annotations.py

# Monitoring & debugging
python 04_monitoring_and_debugging.py

# Prompt management
python 05_prompt_management.py

# Multi-agent workflows
python 06_advanced_multi_agent.py
```

## Understanding the Output

When you run an example, you'll see:

```
==============================================================
Customer Support Agent - Processing Query
==============================================================
Customer ID: CUST_001
Query: My account is locked!
==============================================================

  😊 Sentiment: negative
  🏷️  Category: account_management
  ⚡ Priority: high
  📚 Research: 156 chars
  ✍️  Response generated (523 chars)
  ⭐ Quality Score: 0.85

==============================================================
Response Generated
==============================================================
[Your AI response here]
```

## LangSmith Dashboard Features

### Traces Tab
- See every step of your agent
- View inputs, outputs, timing
- Debug errors easily

### Datasets Tab
- Manage test datasets
- Version control for examples
- Reuse across evaluations

### Evaluation Tab
- Compare different versions
- See metrics and scores
- Track improvements

### Feedback Tab
- User ratings and comments
- Trends over time
- Quality metrics

## Common Patterns

### 1. Add Tracing to Your Function

```python
from langsmith import traceable

@traceable(name="my_function")
def my_function(input):
    # Your code here
    return output
```

### 2. Create a LangGraph Agent

```python
from langgraph.graph import StateGraph, END

workflow = StateGraph(MyState)
workflow.add_node("step1", step1_function)
workflow.add_node("step2", step2_function)
workflow.add_edge("step1", "step2")
workflow.add_edge("step2", END)

app = workflow.compile()
result = app.invoke(initial_state)
```

### 3. Collect Feedback

```python
from langsmith import Client

client = Client()
client.create_feedback(
    run_id=run_id,
    key="user_rating",
    score=0.9,
    comment="Great response!"
)
```

### 4. Run Evaluations

```python
from langsmith.evaluation import evaluate

results = evaluate(
    my_function,
    data="my-dataset",
    evaluators=[my_evaluator]
)
```

## Tips for Success

1. **Start Simple**: Run `01_basic_agent_with_tracing.py` first
2. **Check Dashboard**: Always verify traces appear in LangSmith
3. **Read Comments**: Each file has detailed comments explaining concepts
4. **Experiment**: Modify the examples for your use case
5. **Use Tags**: Tag your runs for easy filtering

## Troubleshooting

### "No traces appearing"
- Wait 5-10 seconds (traces are async)
- Check you're in the right project: `langsmith-all-features`
- Verify `LANGCHAIN_TRACING_V2=true` in `.env`

### "API key error"
- Confirm `.env` file is in the same directory
- Check no quotes around API keys in `.env`

### "Module not found"
- Run: `pip install -r requirements.txt`
- Use Python 3.8 or higher

## Next Steps

1. ✅ Run the complete example
2. ✅ View traces in dashboard
3. ✅ Try each individual example
4. ✅ Modify examples for your use case
5. ✅ Build your own agent!

## Support Resources

- **LangSmith Docs**: https://docs.smith.langchain.com/
- **LangGraph Docs**: https://langchain-ai.github.io/langgraph/
- **Examples**: All files in this directory have detailed comments

---

**Ready to build amazing AI agents with full observability! 🚀**
