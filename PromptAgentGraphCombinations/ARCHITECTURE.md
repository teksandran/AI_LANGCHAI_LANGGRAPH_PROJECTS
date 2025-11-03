# Architecture Guide: Prompt + Agent + Graph Combinations

## Table of Contents
1. [Core Concepts](#core-concepts)
2. [Layer Architecture](#layer-architecture)
3. [Pattern Catalog](#pattern-catalog)
4. [Design Principles](#design-principles)
5. [Implementation Strategies](#implementation-strategies)
6. [Advanced Compositions](#advanced-compositions)

## Core Concepts

### The Three Pillars

Every sophisticated LangChain/LangGraph application is built on three foundational layers:

```
┌─────────────────────────────────────┐
│         PROMPTS (Layer 1)           │  What to do and how
│  Define task, format, constraints   │
└─────────────────────────────────────┘
              ↓
┌─────────────────────────────────────┐
│         AGENTS (Layer 2)            │  Who does it
│   Reasoning, decision-making nodes  │
└─────────────────────────────────────┘
              ↓
┌─────────────────────────────────────┐
│         GRAPHS (Layer 3)            │  Workflow orchestration
│   State flow, routing, control      │
└─────────────────────────────────────┘
```

### Why Layer Combinations Matter

Individual layers are powerful, but **combining** them creates emergent capabilities:

- **Prompts alone**: Static, one-shot responses
- **Prompts + Agents**: Dynamic reasoning but linear flow
- **Prompts + Agents + Graphs**: Complex workflows with branching, loops, and multi-agent coordination

## Layer Architecture

### Layer 1: Prompts

**Purpose**: Define the cognitive frame for the LLM

**Types**:
```javascript
// 1. Instructional Prompts
const INSTRUCTION_PROMPT = `You are a {role}.
Task: {task}
Output format: {format}`;

// 2. ReAct Prompts (Reasoning + Acting)
const REACT_PROMPT = `Think step by step:
Thought: [reasoning]
Action: [tool to use]
Observation: [result]`;

// 3. Planning Prompts
const PLANNING_PROMPT = `Break this goal into steps:
Goal: {goal}
Steps:
1. ...`;

// 4. Reflection Prompts
const REFLECTION_PROMPT = `Evaluate this output:
Output: {output}
Criteria: {criteria}
Score: ...`;

// 5. Router Prompts
const ROUTER_PROMPT = `Classify this into one category:
Input: {input}
Categories: {categories}
Classification: ...`;
```

**Best Practices**:
- Be specific about role and task
- Define output format explicitly
- Include examples (few-shot) when possible
- Use structured formats for parsing
- Add constraints and boundaries

### Layer 2: Agents (Nodes)

**Purpose**: Encapsulate reasoning and decision-making logic

**Node Types**:

```javascript
// 1. Reasoning Node
async function reasoningNode(state) {
  const llm = new ChatOpenAI({...});
  const response = await llm.invoke(prompt);
  return { ...state, thought: response };
}

// 2. Tool Execution Node
async function toolNode(state) {
  const results = await executeTool(state.toolCall);
  return { ...state, toolResults: results };
}

// 3. Decision Node
async function decisionNode(state) {
  const decision = await llm.invoke(decisionPrompt);
  return { ...state, nextAction: decision };
}

// 4. Aggregation Node
async function aggregationNode(state) {
  const summary = combineResults(state.results);
  return { ...state, finalOutput: summary };
}

// 5. Validation Node
async function validationNode(state) {
  const isValid = await validate(state.output);
  return { ...state, isValid };
}
```

**Design Principles**:
- **Single Responsibility**: Each node does one thing well
- **State Immutability**: Return new state, don't mutate
- **Error Handling**: Gracefully handle failures
- **Observability**: Log key decisions and outputs
- **Testability**: Nodes should be unit-testable

### Layer 3: Graphs (Orchestration)

**Purpose**: Define workflow, state transitions, and control flow

**Graph Patterns**:

```javascript
// 1. Linear Flow
workflow.addEdge("A", "B");
workflow.addEdge("B", "C");

// 2. Conditional Branching
workflow.addConditionalEdges(
  "router",
  (state) => state.category,
  {
    "A": "handlerA",
    "B": "handlerB"
  }
);

// 3. Loop Pattern
workflow.addConditionalEdges(
  "node",
  (state) => state.shouldContinue ? "node" : "end",
  { node: "node", end: END }
);

// 4. Fan-out / Fan-in
workflow.addNode("parallel1", node1);
workflow.addNode("parallel2", node2);
workflow.addNode("aggregator", aggregateNode);
workflow.addEdge("parallel1", "aggregator");
workflow.addEdge("parallel2", "aggregator");

// 5. Hierarchical (Supervisor Pattern)
workflow.addNode("supervisor", supervisorNode);
workflow.addNode("worker1", worker1Node);
workflow.addNode("worker2", worker2Node);
workflow.addConditionalEdges("supervisor", routeToWorker);
workflow.addEdge("worker1", "supervisor");
workflow.addEdge("worker2", "supervisor");
```

## Pattern Catalog

### Pattern 1: ReAct (Reasoning + Acting)

**Structure**:
```
┌──────────┐     ┌──────────┐     ┌──────────┐
│ Reasoning│────▶│   Tool   │────▶│ Reasoning│
│   Node   │◀────│Execution │◀────│   Node   │
└──────────┘     └──────────┘     └──────────┘
     │                                  │
     └──────────────┬───────────────────┘
                    ▼
                  [END]
```

**When to Use**:
- Tasks requiring tools (search, calculator, APIs)
- Step-by-step problem solving
- Information gathering and synthesis

**Strengths**:
- Natural reasoning flow
- Flexible tool usage
- Good for interactive tasks

**Limitations**:
- Can get stuck in loops
- Limited long-term planning
- Needs good stopping criteria

### Pattern 2: Plan-and-Execute

**Structure**:
```
┌─────────┐
│ Planner │ (Creates plan)
└────┬────┘
     │
     ▼
┌─────────┐
│Executor │ (Executes step 1)
└────┬────┘
     │
     ▼
┌─────────┐
│Executor │ (Executes step 2)
└────┬────┘
     │
     ▼
┌─────────┐
│ Replanner│ (Check & adjust)
└─────────┘
```

**When to Use**:
- Complex, multi-step objectives
- Tasks benefiting from upfront planning
- Workflows with dependencies

**Strengths**:
- Clear separation of planning/execution
- Better for long-horizon tasks
- Enables backtracking and replanning

**Limitations**:
- More complex state management
- Overhead for simple tasks
- Plans can become stale

### Pattern 3: Reflection

**Structure**:
```
┌──────────┐     ┌──────────┐     ┌──────────┐
│Generator │────▶│  Critic  │────▶│ Reviser  │
└──────────┘     └──────────┘     └──────────┘
     ▲                                  │
     └──────────────────────────────────┘
                (Loop until approved)
```

**When to Use**:
- Tasks requiring high quality output
- Self-improving systems
- Content that needs validation

**Strengths**:
- Higher quality outputs
- Catches errors before finalization
- Learns from mistakes

**Limitations**:
- Higher latency (multiple LLM calls)
- Increased cost
- Needs good evaluation criteria

### Pattern 4: RAG (Retrieval-Augmented Generation)

**Structure**:
```
┌────────┐
│ Query  │
└───┬────┘
    ▼
┌────────────┐
│  Retrieval │ (Vector search)
└─────┬──────┘
      ▼
┌─────────────┐
│  Reranking  │ (Optional)
└──────┬──────┘
       ▼
┌──────────────┐
│  Generation  │ (With context)
└──────────────┘
```

**When to Use**:
- Question answering over documents
- Knowledge-intensive tasks
- When you need grounded responses

**Strengths**:
- Factually grounded
- Scales to large datasets
- Reduces hallucinations

**Limitations**:
- Requires vector store setup
- Quality depends on retrieval
- Context window limits

### Pattern 5: Router / Conditional

**Structure**:
```
               ┌──────────┐
               │  Router  │
               └────┬─────┘
                    │
        ┌───────────┼───────────┐
        ▼           ▼           ▼
   ┌────────┐ ┌────────┐ ┌────────┐
   │Handler │ │Handler │ │Handler │
   │   A    │ │   B    │ │   C    │
   └────────┘ └────────┘ └────────┘
```

**When to Use**:
- Multi-domain systems
- Intent classification
- Dynamic workflow routing

**Strengths**:
- Specialized handling per domain
- Scalable to many domains
- Clear separation of concerns

**Limitations**:
- Routing accuracy critical
- Increased system complexity
- Potential for misrouting

### Pattern 6: Supervisor / Multi-Agent

**Structure**:
```
      ┌────────────┐
      │ Supervisor │
      └─────┬──────┘
            │
   ┌────────┼────────┐
   ▼        ▼        ▼
┌──────┐┌──────┐┌──────┐
│Agent1││Agent2││Agent3│
└───┬──┘└───┬──┘└───┬──┘
    │       │       │
    └───────┼───────┘
            ▼
      ┌────────────┐
      │ Supervisor │ (Aggregates)
      └────────────┘
```

**When to Use**:
- Complex tasks needing specialization
- Team-based problem solving
- Hierarchical workflows

**Strengths**:
- Leverages specialized agents
- Coordinated teamwork
- Scalable complexity

**Limitations**:
- Coordination overhead
- Potential for miscommunication
- More expensive (multiple agents)

## Design Principles

### 1. State Design

**Good State Design**:
```javascript
class WellDesignedState {
  // Input
  userQuery = "";

  // Progress tracking
  currentStep = 0;
  completedSteps = [];

  // Intermediate results
  retrievedDocs = [];
  generatedDraft = "";

  // Control flow
  shouldContinue = true;
  currentPhase = "retrieval";

  // Output
  finalAnswer = "";

  // Metadata
  timestamp = Date.now();
  confidenceScore = 0;
}
```

**Principles**:
- Group related fields
- Separate input, intermediate, and output
- Include control flow flags
- Add metadata for observability
- Use semantic names

### 2. Error Handling

**Patterns**:
```javascript
// 1. Graceful Degradation
async function robustNode(state) {
  try {
    const result = await riskyOperation(state);
    return { ...state, result, error: null };
  } catch (error) {
    console.error("Error:", error);
    return {
      ...state,
      result: null,
      error: error.message,
      shouldRetry: true
    };
  }
}

// 2. Retry with Backoff
function shouldRetry(state) {
  if (!state.error) return "continue";
  if (state.retryCount >= 3) return "fail";

  return "retry";
}

// 3. Fallback Strategies
async function nodeWithFallback(state) {
  try {
    return await primaryStrategy(state);
  } catch (error) {
    console.log("Primary failed, using fallback");
    return await fallbackStrategy(state);
  }
}
```

### 3. Observability

**Logging Strategy**:
```javascript
async function observableNode(state) {
  const startTime = Date.now();

  console.log(`[${new Date().toISOString()}] Node started`);
  console.log(`  Input: ${JSON.stringify(state.input)}`);

  try {
    const result = await processNode(state);

    const duration = Date.now() - startTime;
    console.log(`  Duration: ${duration}ms`);
    console.log(`  Output: ${JSON.stringify(result)}`);

    return result;
  } catch (error) {
    console.error(`  Error: ${error.message}`);
    throw error;
  }
}
```

### 4. Testability

**Testing Patterns**:
```javascript
// 1. Mock LLMs
const mockLLM = {
  invoke: async (input) => ({
    content: "mocked response"
  })
};

// 2. Deterministic State
const testState = {
  query: "test query",
  results: ["result1", "result2"],
  iteration: 0
};

// 3. Isolated Node Testing
test("reasoning node should generate thought", async () => {
  const result = await reasoningNode(testState);
  expect(result.thought).toBeDefined();
});

// 4. Integration Testing
test("full graph should produce output", async () => {
  const graph = createGraph();
  const result = await graph.invoke(testState);
  expect(result.finalAnswer).toBeDefined();
});
```

## Advanced Compositions

### Composition 1: ReAct + Reflection

**Purpose**: Tool-using agent with self-correction

```javascript
const workflow = new StateGraph({...});

// ReAct loop
workflow.addNode("reasoning", reactReasoningNode);
workflow.addNode("tools", toolExecutionNode);

// Reflection layer
workflow.addNode("critic", criticNode);
workflow.addNode("revise", revisionNode);

// Flow: Reasoning → Tools → Reasoning → Critic → Revise → Reasoning
workflow.addConditionalEdges("reasoning", routeReActOrCritic);
workflow.addEdge("tools", "reasoning");
workflow.addConditionalEdges("critic", routeCriticDecision);
workflow.addEdge("revise", "reasoning");
```

### Composition 2: Router + RAG

**Purpose**: Domain-specific knowledge bases

```javascript
const workflow = new StateGraph({...});

workflow.addNode("router", domainClassifier);
workflow.addNode("tech_rag", techKnowledgeRAG);
workflow.addNode("finance_rag", financeKnowledgeRAG);
workflow.addNode("general_rag", generalKnowledgeRAG);

// Route to appropriate knowledge base
workflow.addConditionalEdges("router", routeToDomain);
```

### Composition 3: Plan + Execute + Memory

**Purpose**: Long-running tasks with context preservation

```javascript
const workflow = new StateGraph({...});

workflow.addNode("planner", plannerWithMemory);
workflow.addNode("executor", executorNode);
workflow.addNode("memory_update", memoryUpdateNode);

// Each execution updates memory
workflow.addEdge("executor", "memory_update");
workflow.addEdge("memory_update", "planner");
```

### Composition 4: Supervisor + Specialized Agents

**Purpose**: Complex multi-agent coordination

```javascript
const workflow = new StateGraph({...});

workflow.addNode("supervisor", supervisorNode);
workflow.addNode("researcher", researchAgent);
workflow.addNode("analyst", analysisAgent);
workflow.addNode("writer", writerAgent);
workflow.addNode("reviewer", reviewAgent);

// Supervisor delegates to specialists
workflow.addConditionalEdges("supervisor", delegateToAgent);

// All agents report back to supervisor
["researcher", "analyst", "writer", "reviewer"].forEach(agent => {
  workflow.addEdge(agent, "supervisor");
});
```

## Implementation Strategies

### Strategy 1: Start Simple, Compose Later

```javascript
// Step 1: Build simple ReAct agent
const simpleAgent = createReActGraph();

// Step 2: Add reflection layer
const reflectiveAgent = addReflectionLayer(simpleAgent);

// Step 3: Add routing for multi-domain
const multiDomainAgent = addRouting(reflectiveAgent);
```

### Strategy 2: Modular Components

```javascript
// Reusable components
const reflectionModule = {
  nodes: { critic: criticNode, revise: reviseNode },
  edges: [["critic", "revise"], ["revise", "generator"]]
};

const ragModule = {
  nodes: { retrieval: retrievalNode, generation: generationNode },
  edges: [["retrieval", "generation"]]
};

// Compose modules
function composeModules(modules) {
  const workflow = new StateGraph({...});
  modules.forEach(mod => {
    Object.entries(mod.nodes).forEach(([name, node]) =>
      workflow.addNode(name, node)
    );
    mod.edges.forEach(([from, to]) =>
      workflow.addEdge(from, to)
    );
  });
  return workflow;
}
```

### Strategy 3: Configuration-Driven Graphs

```javascript
const graphConfig = {
  nodes: [
    { name: "router", handler: routerNode },
    { name: "technical", handler: technicalNode },
    { name: "general", handler: generalNode }
  ],
  edges: [
    {
      from: "router",
      to: "conditional",
      condition: (state) => state.category,
      routes: { technical: "technical", general: "general" }
    }
  ]
};

const graph = buildGraphFromConfig(graphConfig);
```

## Conclusion

The power of LangChain/LangGraph comes from **thoughtful composition** of prompts, agents, and graphs. Each layer serves a purpose:

- **Prompts** define the cognitive frame
- **Agents** provide reasoning capabilities
- **Graphs** orchestrate complex workflows

By understanding these patterns and principles, you can build sophisticated AI systems that are:
- **Maintainable**: Clear structure and separation of concerns
- **Scalable**: Modular components that compose well
- **Robust**: Error handling and validation built-in
- **Observable**: Logging and monitoring throughout

Choose your patterns based on your use case, start simple, and compose as complexity demands.
