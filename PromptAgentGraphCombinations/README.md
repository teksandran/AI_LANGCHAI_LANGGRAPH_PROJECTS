# Prompt + Agent + Graph Layer Combinations

A comprehensive collection of workable implementations demonstrating powerful combinations of Prompts, Agents, and Graphs using LangChain and LangGraph.

## 🎉 Now Available in Both JavaScript and Python!

This repository provides **13 production-ready examples** (7 JavaScript + 6 Python) of combining different layers of the LangChain/LangGraph ecosystem to build sophisticated AI applications.

## Overview

Each example demonstrates a specific pattern optimized for particular use cases, with implementations in both JavaScript/TypeScript and Python.

## Architecture

The implementations follow a layered architecture:

```
┌─────────────────────────────────────────────┐
│  Layer 1: PROMPTS                           │
│  - Define task instructions                │
│  - Structure input/output formats          │
│  - Specify reasoning patterns              │
└─────────────────────────────────────────────┘
                    ↓
┌─────────────────────────────────────────────┐
│  Layer 2: TOOLS                             │
│  - External capabilities                    │
│  - API integrations                         │
│  - Utility functions                        │
└─────────────────────────────────────────────┘
                    ↓
┌─────────────────────────────────────────────┐
│  Layer 3: STATE                             │
│  - Define conversation state                │
│  - Track execution progress                 │
│  - Maintain context                         │
└─────────────────────────────────────────────┘
                    ↓
┌─────────────────────────────────────────────┐
│  Layer 4: AGENT NODES                       │
│  - Reasoning nodes                          │
│  - Tool execution nodes                     │
│  - Decision nodes                           │
└─────────────────────────────────────────────┘
                    ↓
┌─────────────────────────────────────────────┐
│  Layer 5: GRAPH ORCHESTRATION               │
│  - Define workflow                          │
│  - Conditional routing                      │
│  - State transitions                        │
└─────────────────────────────────────────────┘
```

## Installation

### JavaScript/TypeScript

```bash
# Install dependencies
npm install

# Set up environment variables
cp .env.example .env
# Edit .env and add your API keys

# Run first example
npm run react-example
```

### Python

```bash
# Navigate to Python directory
cd python

# Create virtual environment
python -m venv venv
source venv/bin/activate  # or venv\Scripts\activate on Windows

# Install dependencies
pip install -r requirements.txt

# Set up environment variables
cp .env.example .env
# Edit .env and add your API keys

# Run first example
python examples/01_react_tool_orchestration.py
```

## Examples

### 1. ReAct Agent with Tool Orchestration

**Pattern**: ReActPrompt + ReActAgent + ToolOrchestrationGraph

**Use Case**: Action-oriented assistants (search, calculator, data fetcher)

**Why This Combination**:
- Natural reasoning-action loop
- Simple to implement
- Great tool calling accuracy
- Ideal for tasks requiring multiple tool interactions

**Key Features**:
- Iterative thought-action-observation pattern
- Multiple tool coordination
- State-based execution tracking
- Automatic retry and error handling

**Run Example**:
```bash
npm run react-example
```

**Code**: [examples/01_react_tool_orchestration.js](examples/01_react_tool_orchestration.js)

---

### 2. Plan and Execute Agent

**Pattern**: PlanPrompt + PlanAndExecuteAgent + PlanAndExecuteGraph

**Use Case**: Long-horizon tasks like travel planning, workflow automation

**Why This Combination**:
- Separates strategic planning from tactical execution
- Supports multi-step objectives
- Enables plan refinement based on results
- Better for complex goals requiring multiple phases

**Key Features**:
- Explicit planning phase
- Sequential step execution
- Dynamic replanning capability
- Context accumulation across steps

**Run Example**:
```bash
npm run plan-execute
```

**Code**: [examples/02_plan_and_execute.js](examples/02_plan_and_execute.js)

---

### 3. Reflection Agent

**Pattern**: ReflectionPrompt + ReflectionAgent + ReflectionGraph

**Use Case**: Auto-correcting chatbots, summarizers, evaluators

**Why This Combination**:
- Enables self-improvement through critique
- Quality validation before final output
- Iterative refinement based on feedback
- Reduces hallucinations and errors

**Key Features**:
- Self-critique loop
- Multi-criteria evaluation
- Configurable quality thresholds
- Automatic revision generation

**Run Example**:
```bash
npm run reflection
```

**Code**: [examples/03_reflection_agent.js](examples/03_reflection_agent.js)

---

### 4. RAG (Retrieval-Augmented Generation)

**Pattern**: RAGPromptTemplate + RetrievalAgent + RAGGraph

**Use Case**: Document QA, internal knowledge bases, enterprise data

**Why This Combination**:
- Grounds responses in factual data
- Scalable to large document collections
- Reduces hallucinations
- Provides source citations

**Key Features**:
- Semantic document retrieval
- Context-grounded generation
- Source tracking and citation
- Retrieval quality evaluation

**Run Example**:
```bash
npm run rag
```

**Code**: [examples/04_rag_retrieval.js](examples/04_rag_retrieval.js)

---

### 5. Router Agent with Conditional Edges

**Pattern**: RouterPrompt + RouterAgent + ConditionalEdgeGraph

**Use Case**: Intent classification, domain routing, contextual assistants

**Why This Combination**:
- Dynamic routing based on input classification
- Specialized handlers for different domains
- Unified interface for multi-domain systems
- Extensible with sub-routing

**Key Features**:
- Intent classification
- Domain-specific agents
- Conditional graph routing
- Multi-level routing support

**Run Example**:
```bash
npm run router
```

**Code**: [examples/05_router_conditional.js](examples/05_router_conditional.js)

---

## Complete Layer Combination Reference

| Layer Combination | Components | Why Recommended | Use Case |
|-------------------|------------|-----------------|----------|
| **ReAct + Tools** | ReActPrompt, ReActAgent, ToolOrchestrationGraph | Natural reasoning-action loop, simple implementation | Action-oriented assistants |
| **Plan & Execute** | PlanPrompt, PlanAndExecuteAgent, PlanAndExecuteGraph | Separates planning from execution | Long-horizon tasks |
| **Reflection** | ReflectionPrompt, ReflectionAgent, ReflectionGraph | Self-improvement and validation | Auto-correcting systems |
| **RAG** | RAGPromptTemplate, RetrievalAgent, RAGGraph | Grounded in factual data | Document QA, knowledge bases |
| **Router** | RouterPrompt, RouterAgent, ConditionalEdgeGraph | Dynamic routing and branching | Multi-domain assistants |
| **Supervisor** | GoalPrompt, SupervisorAgent, SupervisorGraph | Centralized coordination | Hierarchical multi-agent |
| **Critic** | CriticPrompt, EvaluatorAgent, EvaluatorGraph | Human-like judgment | Model evaluation pipelines |
| **HITL** | HumanInLoopPrompt, HITLAgent, HumanInLoopGraph | Safety through review | Regulated workflows |
| **Memory-Augmented** | GoalPrompt, PlanAndExecuteAgent, MemoryAugmentedGraph | Context continuity | AI assistants, project managers |
| **Multi-Agent** | RouterChain, MultiPromptChain, MultiAgentGraph | Flexible routing with personas | Unified multi-domain |

## Advanced Patterns

### Combining Multiple Patterns

You can combine multiple patterns for more sophisticated systems:

**Example: ReAct + Reflection**
```javascript
// Reason-act loop with self-correction
const workflow = new StateGraph({...});
workflow.addNode("react_agent", reactNode);
workflow.addNode("critic", criticNode);
workflow.addNode("revise", reviseNode);
// Add conditional edges based on critique
```

**Example: RAG + Plan & Execute**
```javascript
// Planning with knowledge base grounding
const workflow = new StateGraph({...});
workflow.addNode("retrieval", retrievalNode);
workflow.addNode("planner", plannerNode);
workflow.addNode("executor", executorNode);
// Planner uses retrieved context
```

**Example: Router + Supervisor**
```javascript
// Route to specialized supervisors
const workflow = new StateGraph({...});
workflow.addNode("router", routerNode);
workflow.addNode("technical_supervisor", technicalSupervisorNode);
workflow.addNode("creative_supervisor", creativeSupervisorNode);
// Each supervisor manages sub-agents
```

## State Management Best Practices

### 1. Define Clear State Schemas
```javascript
class AgentState {
  // Required fields
  query = "";

  // Execution tracking
  currentStep = 0;
  maxSteps = 10;

  // Results
  results = [];

  // Control flow
  shouldContinue = true;
}
```

### 2. Immutable State Updates
```javascript
async function nodeFunction(state) {
  // Return new state, don't modify existing
  return {
    ...state,
    newField: "value",
    arrayField: [...state.arrayField, newItem]
  };
}
```

### 3. Conditional Edge Logic
```javascript
function shouldContinue(state) {
  if (state.isComplete) return "end";
  if (state.needsRetry) return "retry";
  if (state.currentStep >= state.maxSteps) return "finalize";
  return "continue";
}
```

## Prompt Engineering Tips

### 1. Structure for Consistency
```javascript
const STRUCTURED_PROMPT = `You are a [ROLE].

Task: {task}

Context:
{context}

Instructions:
1. [Step 1]
2. [Step 2]
3. [Step 3]

Format your response as:
[EXPECTED FORMAT]

Response:`;
```

### 2. Few-Shot Examples
```javascript
const FEW_SHOT_PROMPT = `Examples:

Input: "Calculate 5 + 3"
Output: "8"

Input: "Calculate 10 * 2"
Output: "20"

Now solve:
Input: "{query}"
Output:`;
```

### 3. Chain-of-Thought
```javascript
const COT_PROMPT = `Let's solve this step by step:

1. First, identify what we know
2. Next, determine what we need to find
3. Then, apply the appropriate method
4. Finally, verify the result

Problem: {problem}

Solution:`;
```

## Tool Design Patterns

### 1. Tool with Validation
```javascript
const validatedTool = tool(
  async ({ input }) => {
    // Validate input
    if (!input || input.length === 0) {
      throw new Error("Input cannot be empty");
    }

    // Execute
    const result = await execute(input);

    // Validate output
    if (!result) {
      return "No results found";
    }

    return result;
  },
  {
    name: "tool_name",
    description: "Clear description",
    schema: z.object({
      input: z.string().describe("Input description")
    })
  }
);
```

### 2. Tool with Error Handling
```javascript
const robustTool = tool(
  async ({ query }) => {
    try {
      return await riskyOperation(query);
    } catch (error) {
      console.error("Tool error:", error);
      return `Error: ${error.message}. Please try rephrasing.`;
    }
  },
  { /* schema */ }
);
```

### 3. Tool with Retry Logic
```javascript
const retryTool = tool(
  async ({ input }, retries = 3) => {
    for (let i = 0; i < retries; i++) {
      try {
        return await unstableOperation(input);
      } catch (error) {
        if (i === retries - 1) throw error;
        await sleep(1000 * (i + 1)); // Exponential backoff
      }
    }
  },
  { /* schema */ }
);
```

## Performance Optimization

### 1. Parallel Tool Execution
```javascript
async function parallelToolNode(state) {
  const toolCalls = state.pendingTools;

  // Execute all tools in parallel
  const results = await Promise.all(
    toolCalls.map(tc => executeTool(tc))
  );

  return { ...state, results };
}
```

### 2. Caching
```javascript
const cache = new Map();

async function cachedRetrievalNode(state) {
  const cacheKey = state.query;

  if (cache.has(cacheKey)) {
    console.log("Cache hit");
    return { ...state, results: cache.get(cacheKey) };
  }

  const results = await expensiveRetrieval(state.query);
  cache.set(cacheKey, results);

  return { ...state, results };
}
```

### 3. Streaming for Long Operations
```javascript
async function streamingNode(state) {
  const stream = await llm.stream(prompt);

  for await (const chunk of stream) {
    console.log(chunk.content); // Stream to user
  }

  return state;
}
```

## Testing Strategies

### 1. Unit Test Individual Nodes
```javascript
describe("ReasoningNode", () => {
  test("should generate thought and action", async () => {
    const state = { query: "test" };
    const result = await reasoningNode(state);

    expect(result.thought).toBeDefined();
    expect(result.action).toBeDefined();
  });
});
```

### 2. Integration Test Full Graphs
```javascript
describe("RAG Graph", () => {
  test("should retrieve and generate", async () => {
    const graph = createRAGGraph(vectorStore);
    const result = await graph.invoke({
      question: "What is LangChain?"
    });

    expect(result.answer).toBeDefined();
    expect(result.sources.length).toBeGreaterThan(0);
  });
});
```

### 3. Mock External Dependencies
```javascript
const mockTool = tool(
  async ({ query }) => {
    return "mock result";
  },
  { /* schema */ }
);

// Use mock in tests
const graph = createGraph([mockTool]);
```

## Common Patterns and Solutions

### Pattern 1: Retry with Exponential Backoff
```javascript
function shouldRetry(state) {
  if (!state.lastError) return "continue";
  if (state.retryCount >= state.maxRetries) return "fail";

  const backoff = Math.pow(2, state.retryCount) * 1000;
  setTimeout(() => {}, backoff);

  return "retry";
}
```

### Pattern 2: Consensus from Multiple Agents
```javascript
async function consensusNode(state) {
  const responses = await Promise.all([
    agent1.invoke(state.query),
    agent2.invoke(state.query),
    agent3.invoke(state.query)
  ]);

  const consensus = await llm.invoke({
    prompt: "Find consensus among these responses: " +
            responses.join("\n")
  });

  return { ...state, answer: consensus };
}
```

### Pattern 3: Human-in-the-Loop Approval
```javascript
async function approvalNode(state) {
  const needsApproval = state.action.risk === "high";

  if (needsApproval) {
    // In production, wait for human input
    console.log("Waiting for approval...");
    const approved = await waitForHumanApproval(state.action);

    if (!approved) {
      return { ...state, status: "rejected" };
    }
  }

  return { ...state, status: "approved" };
}
```

## Environment Variables

Required environment variables:

```bash
# OpenAI (required for most examples)
OPENAI_API_KEY=sk-...

# Anthropic (optional, for Claude examples)
ANTHROPIC_API_KEY=sk-ant-...

# Tavily (optional, for real search)
TAVILY_API_KEY=tvly-...
```

## Project Structure

```
PromptAgentGraphCombinations/
├── examples/
│   ├── 01_react_tool_orchestration.js
│   ├── 02_plan_and_execute.js
│   ├── 03_reflection_agent.js
│   ├── 04_rag_retrieval.js
│   └── 05_router_conditional.js
├── package.json
├── .env.example
├── .gitignore
└── README.md
```

## Contributing

Contributions are welcome! Please follow these guidelines:

1. Follow the existing code structure
2. Add comprehensive comments
3. Include console logging for observability
4. Test your implementation
5. Update README with new patterns

## Resources

- [LangChain Documentation](https://js.langchain.com/)
- [LangGraph Documentation](https://langchain-ai.github.io/langgraphjs/)
- [OpenAI API Reference](https://platform.openai.com/docs)
- [Prompt Engineering Guide](https://www.promptingguide.ai/)

## License

MIT

## Support

For questions or issues:
- Open a GitHub issue
- Check the examples for similar patterns
- Review the LangChain/LangGraph documentation

---

Built with LangChain, LangGraph, and OpenAI
