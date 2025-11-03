# Installation and Run Guide

## 🚀 Get Started in 3 Commands!

```bash
# 1. Navigate to the project
cd "c:\New Development 2025\AI ML\Agentic AI\_____CodePractice-LangChain-LangGraph_____\LangSmithAllFeatures"

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run the complete example
python 07_complete_example.py
```

---

## ✅ Step-by-Step Installation

### Step 1: Verify Python Version

Make sure you have Python 3.8 or higher:

```bash
python --version
```

Should show: `Python 3.8.x` or higher

### Step 2: Navigate to Project Directory

```bash
cd "c:\New Development 2025\AI ML\Agentic AI\_____CodePractice-LangChain-LangGraph_____\LangSmithAllFeatures"
```

### Step 3: Install Required Packages

```bash
pip install -r requirements.txt
```

This will install:
- `langchain` - LangChain framework
- `langchain-openai` - OpenAI integration
- `langchain-core` - Core utilities
- `langgraph` - Graph-based agent framework
- `langsmith` - LangSmith SDK
- `python-dotenv` - Environment variable management
- `pydantic` - Data validation

**Expected output**: You'll see each package being downloaded and installed.

### Step 4: Verify Setup

Run the test script to verify everything is configured:

```bash
python test_setup.py
```

**Expected output**: All checks should show ✅ (checkmarks)

If any checks fail, see the [Troubleshooting](#troubleshooting) section below.

---

## 🎯 Running the Examples

### Option 1: Complete Example (Recommended First!)

Run the complete customer support system that demonstrates all features:

```bash
python 07_complete_example.py
```

**What it does**:
- Processes customer queries
- Shows sentiment analysis, categorization, priority
- Generates responses
- Collects feedback
- Creates evaluations
- Displays everything in real-time

**Expected output**: You'll see formatted output with emojis and detailed information about each step.

**Time**: ~2-3 minutes

### Option 2: Individual Examples (Learning Path)

Run examples in order to learn each feature:

```bash
# 1. Basic agent with tracing (Start here!)
python 01_basic_agent_with_tracing.py

# 2. Evaluation and datasets
python 02_evaluation_with_datasets.py

# 3. Feedback collection
python 03_feedback_and_annotations.py

# 4. Monitoring and debugging
python 04_monitoring_and_debugging.py

# 5. Prompt management
python 05_prompt_management.py

# 6. Multi-agent workflows
python 06_advanced_multi_agent.py
```

Each example takes 1-3 minutes to run and teaches specific concepts.

---

## 📊 Viewing Results in LangSmith Dashboard

### Step 1: Open LangSmith Dashboard

Go to: https://smith.langchain.com

### Step 2: Find Your Project

Look for project named: `langsmith-all-features`

### Step 3: Explore Traces

Click on "Traces" tab to see:
- Complete execution traces
- Individual steps and timing
- Inputs and outputs
- Token usage
- Any errors

### Step 4: View Evaluations

Click on "Evaluation" tab to see:
- Evaluation runs
- Scores and metrics
- Comparison charts

### Step 5: Check Feedback

Click on "Feedback" tab to see:
- User ratings
- Comments
- Trends over time

---

## 🛠️ Troubleshooting

### Issue: "pip: command not found"

**Solution**: Use `python -m pip` instead:
```bash
python -m pip install -r requirements.txt
```

### Issue: "Permission denied" during installation

**Solution**: Install in user directory:
```bash
pip install --user -r requirements.txt
```

Or use a virtual environment:
```bash
python -m venv venv
venv\Scripts\activate  # On Windows
pip install -r requirements.txt
```

### Issue: "No module named 'langchain'"

**Solution**: Packages not installed. Run:
```bash
pip install -r requirements.txt
```

### Issue: "OPENAI_API_KEY not found"

**Solution**: Your API key is already in the `.env` file. Make sure you're running from the correct directory.

To verify:
```bash
python -c "import config; print('Config loaded successfully')"
```

### Issue: Traces not appearing in dashboard

**Solution**:
1. Wait 5-10 seconds (traces are uploaded asynchronously)
2. Refresh the page
3. Make sure you're looking at the correct project: `langsmith-all-features`
4. Check that `LANGCHAIN_TRACING_V2=true` in `.env`

### Issue: "Rate limit exceeded"

**Solution**: You're making too many API calls too quickly. Add delays:
```python
import time
time.sleep(1)  # Wait 1 second between calls
```

### Issue: Examples run but show errors

**Solution**: This is often intentional! Some examples demonstrate error handling. Check the example description.

### Issue: "UnicodeEncodeError" on Windows

**Solution**: The scripts handle this automatically. If you still see errors, run:
```bash
chcp 65001
python your_script.py
```

---

## 💡 Quick Reference

### Test Setup
```bash
python test_setup.py
```

### Run Complete Example
```bash
python 07_complete_example.py
```

### Check Utilities
```bash
python utils.py
```

### View Requirements
```bash
cat requirements.txt
```

### Check Configuration
```bash
python -c "import config; print(f'Project: {config.LANGCHAIN_PROJECT}')"
```

---

## 🎓 Learning Resources

After installation, read these in order:

1. **QUICKSTART.md** - 5-minute guide
2. **PROJECT_OVERVIEW.md** - Complete overview
3. **FEATURES_SUMMARY.md** - Feature details
4. **README.md** - Full documentation

---

## 🔄 Updating Dependencies

To update all packages to latest versions:

```bash
pip install --upgrade -r requirements.txt
```

---

## 📝 Notes

### API Keys
Your API keys are already configured in the `.env` file:
- ✅ LangSmith API Key
- ✅ OpenAI API Key

### Project Name
All traces go to project: `langsmith-all-features`

To change this, edit `.env`:
```
LANGCHAIN_PROJECT=your-project-name
```

### Costs
- LangSmith: Free tier available
- OpenAI: Uses gpt-3.5-turbo (very affordable)
- All examples designed to minimize API calls

### Windows Compatibility
All scripts are tested on Windows and include:
- UTF-8 encoding handling
- Windows path compatibility
- Console color support

---

## ✅ Success Checklist

After installation, you should be able to:

- [x] Run `python test_setup.py` - all checks pass
- [x] Run `python 07_complete_example.py` - completes successfully
- [x] View traces at https://smith.langchain.com
- [x] See project: `langsmith-all-features`
- [x] Navigate through dashboard tabs (Traces, Evaluation, Feedback)

---

## 🎉 You're Ready!

If all checks pass, you're ready to:
1. Explore the examples
2. Modify them for your use case
3. Build your own agents
4. Deploy to production

**Start here**: `python 07_complete_example.py`

Then read: `QUICKSTART.md` and `FEATURES_SUMMARY.md`

---

## 🆘 Getting Help

If you're stuck:

1. **Run test script**: `python test_setup.py`
2. **Check error messages**: They usually tell you what's wrong
3. **Read documentation**: Check README.md
4. **LangSmith docs**: https://docs.smith.langchain.com/
5. **LangChain docs**: https://python.langchain.com/

---

**Happy Coding! 🚀**
