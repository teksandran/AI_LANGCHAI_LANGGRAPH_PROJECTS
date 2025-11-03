# Quick Start Guide

Get up and running with Prompt + Agent + Graph combinations in 5 minutes.

## Installation

```bash
# 1. Install dependencies
npm install

# 2. Set up environment
cp .env.example .env

# 3. Add your OpenAI API key to .env
# OPENAI_API_KEY=sk-...
```

## Run Your First Example

```bash
# Try the ReAct agent with tool orchestration
npm run react-example
```

You should see output like:
```
🚀 ReAct Agent with Tool Orchestration Example
================================================================================
📝 User Query: What is the capital of France?
💭 Reasoning Node - Iteration 1
🔍 Searching for: capital of France
✅ search result: Paris is the capital of France
📊 Final Result: Paris is the capital of France
```

## Try All Examples

```bash
# 1. ReAct Agent - Tool orchestration
npm run react-example

# 2. Plan and Execute - Multi-step planning
npm run plan-execute

# 3. Reflection Agent - Self-correction
npm run reflection

# 4. RAG - Document retrieval and QA
npm run rag

# 5. Router - Intent classification and routing
npm run router

# 6. Supervisor - Multi-agent coordination
npm run supervisor

# 7. Combined - ReAct + Reflection (Advanced)
npm run combined
```

## Understanding the Examples

### Example 1: ReAct Agent (Easiest)
**File**: [examples/01_react_tool_orchestration.js](examples/01_react_tool_orchestration.js)

**What it does**: Reasons through problems and uses tools to find answers

**Key concepts**:
- Reasoning-action loop
- Tool calling
- State management

**Good for**: Beginners, understanding basic agent patterns

### Example 2: Plan and Execute (Moderate)
**File**: [examples/02_plan_and_execute.js](examples/02_plan_and_execute.js)

**What it does**: Creates a plan, then executes it step-by-step

**Key concepts**:
- Separation of planning and execution
- Sequential task execution
- Dynamic replanning

**Good for**: Understanding structured workflows

### Example 3: Reflection (Moderate)
**File**: [examples/03_reflection_agent.js](examples/03_reflection_agent.js)

**What it does**: Generates content, critiques it, and revises based on feedback

**Key concepts**:
- Self-improvement loops
- Quality evaluation
- Iterative refinement

**Good for**: Understanding quality validation patterns

### Example 4: RAG (Moderate)
**File**: [examples/04_rag_retrieval.js](examples/04_rag_retrieval.js)

**What it does**: Retrieves relevant documents and generates grounded answers

**Key concepts**:
- Vector search
- Context-grounded generation
- Source citation

**Good for**: Understanding knowledge-based systems

### Example 5: Router (Moderate)
**File**: [examples/05_router_conditional.js](examples/05_router_conditional.js)

**What it does**: Classifies queries and routes to specialized handlers

**Key concepts**:
- Intent classification
- Conditional routing
- Domain specialization

**Good for**: Understanding multi-domain systems

### Example 6: Supervisor (Advanced)
**File**: [examples/06_supervisor_multiagent.js](examples/06_supervisor_multiagent.js)

**What it does**: Coordinates multiple specialized agents working as a team

**Key concepts**:
- Multi-agent coordination
- Task delegation
- Result aggregation

**Good for**: Understanding hierarchical agent systems

### Example 7: Combined (Advanced)
**File**: [examples/07_combined_react_reflection.js](examples/07_combined_react_reflection.js)

**What it does**: Combines tool use with self-correction for high-accuracy outputs

**Key concepts**:
- Pattern composition
- Complex state management
- Multi-phase workflows

**Good for**: Understanding advanced compositions

## Core Concepts

### 1. State
Every example uses a state object to track progress:

```javascript
class State {
  input = "";        // User input
  output = "";       // Final result
  iteration = 0;     // Current iteration
  // ... other fields
}
```

### 2. Nodes
Nodes are functions that process state:

```javascript
async function myNode(state) {
  // Process state
  const result = await doSomething(state);

  // Return updated state
  return {
    ...state,
    output: result
  };
}
```

### 3. Graphs
Graphs orchestrate the flow between nodes:

```javascript
const workflow = new StateGraph({...});

workflow.addNode("node1", node1Function);
workflow.addNode("node2", node2Function);

workflow.addEdge("node1", "node2");  // node1 → node2

const graph = workflow.compile();
```

### 4. Conditional Routing
Routes can be conditional:

```javascript
workflow.addConditionalEdges(
  "decision_node",
  (state) => state.shouldContinue ? "continue" : "end",
  {
    continue: "next_node",
    end: END
  }
);
```

## Modify an Example

Let's modify the ReAct example to add a new tool:

**File**: `examples/01_react_tool_orchestration.js`

1. Add a new tool:
```javascript
const weatherTool = tool(
  async ({ location }) => {
    return `The weather in ${location} is sunny and 72°F`;
  },
  {
    name: "weather",
    description: "Get current weather for a location",
    schema: z.object({
      location: z.string()
    })
  }
);

// Add to tools array
const tools = [searchTool, calculatorTool, getCurrentTimeTool, weatherTool];
```

2. Run it:
```bash
npm run react-example
```

The agent will now be able to use the weather tool!

## Build Your Own

Create a new file: `examples/my_custom_agent.js`

```javascript
import { ChatOpenAI } from "@langchain/openai";
import { StateGraph, END } from "@langchain/langgraph";
import dotenv from "dotenv";

dotenv.config();

// Define state
class MyState {
  input = "";
  output = "";
}

// Define node
async function myNode(state) {
  const llm = new ChatOpenAI({ modelName: "gpt-4o-mini" });
  const response = await llm.invoke(state.input);

  return {
    ...state,
    output: response.content
  };
}

// Build graph
function createMyGraph() {
  const workflow = new StateGraph({
    channels: {
      input: null,
      output: null
    }
  });

  workflow.addNode("my_node", myNode);
  workflow.setEntryPoint("my_node");
  workflow.addEdge("my_node", END);

  return workflow.compile();
}

// Run it
async function main() {
  const graph = createMyGraph();
  const result = await graph.invoke({
    input: "Hello, world!",
    output: ""
  });

  console.log(result.output);
}

main();
```

Run it:
```bash
node examples/my_custom_agent.js
```

## Next Steps

1. **Read the Architecture Guide**: [ARCHITECTURE.md](ARCHITECTURE.md) for deep dive into patterns

2. **Experiment with prompts**: Modify prompts in examples to see how behavior changes

3. **Combine patterns**: Try combining ReAct with Reflection, or Router with RAG

4. **Build your use case**: Adapt examples to your specific needs

5. **Add real tools**: Integrate with real APIs (Tavily for search, your own APIs, etc.)

## Common Issues

### Issue: "OPENAI_API_KEY not found"
**Solution**: Make sure you've created `.env` file and added your API key

### Issue: "Module not found"
**Solution**: Run `npm install` to install dependencies

### Issue: "Maximum iterations reached"
**Solution**: Increase `maxIterations` in the state object

### Issue: Tool not being called
**Solution**: Check tool description - make it clear when to use the tool

### Issue: Responses are inconsistent
**Solution**: Lower temperature (0-0.3) for more deterministic outputs

## Resources

- **Examples**: Browse `examples/` directory
- **Architecture**: Read [ARCHITECTURE.md](ARCHITECTURE.md)
- **Main README**: See [README.md](README.md)
- **LangChain Docs**: https://js.langchain.com/
- **LangGraph Docs**: https://langchain-ai.github.io/langgraphjs/

## Get Help

- Check example comments - they explain each section
- Review the console logs - they show execution flow
- Read error messages - they often point to the issue
- Experiment - change values and see what happens!

Happy building! 🚀
