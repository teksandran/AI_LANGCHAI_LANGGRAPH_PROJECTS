/**
 * Example 7: Combined ReAct + Reflection (ADVANCED BONUS)
 *
 * Purpose: Combines reasoning-action loop with self-correction
 * Use Case: High-accuracy knowledge work requiring both tools and validation
 *
 * This implementation demonstrates:
 * - Integration of multiple patterns
 * - Tool use with quality validation
 * - Self-correction based on critique
 * - Complex state management across patterns
 */

import { ChatOpenAI } from "@langchain/openai";
import { ChatPromptTemplate } from "@langchain/core/prompts";
import { StateGraph, END } from "@langchain/langgraph";
import { tool } from "@langchain/core/tools";
import { z } from "zod";
import dotenv from "dotenv";

dotenv.config();

// ============================================================================
// LAYER 1: PROMPTS
// ============================================================================

const REACT_REASONING_PROMPT = `You are a helpful assistant that uses tools to answer questions accurately.

Question: {question}

Tools used so far:
{tool_history}

Think step by step:
1. What information do I need?
2. Which tool should I use?
3. How will this help answer the question?

If you have enough information, provide your final answer.
If you need more information, indicate which tool to use next.

Response:`;

const CRITIC_PROMPT = `You are a critical evaluator checking the accuracy and completeness of answers.

Original question: {question}

Tools used:
{tool_history}

Proposed answer:
{answer}

Evaluate this answer:
1. ACCURACY: Is the information correct based on the tool results?
2. COMPLETENESS: Does it fully answer the question?
3. CLARITY: Is it clear and well-explained?

Provide a score from 1-10 and specific feedback.

Format:
SCORE: [number]
FEEDBACK: [specific feedback]

If score is 8 or above, write "APPROVED" at the end.

Evaluation:`;

const REVISION_PROMPT = `You are revising an answer based on critical feedback.

Original question: {question}

Previous answer:
{previous_answer}

Critique feedback:
{feedback}

Tools available if needed:
{tool_history}

Create an improved answer that addresses the feedback. Be specific and accurate.

Revised answer:`;

// ============================================================================
// LAYER 2: TOOLS
// ============================================================================

const searchTool = tool(
  async ({ query }) => {
    console.log(`   🔍 Searching: ${query}`);

    const mockData = {
      "python version": "The latest Python version is 3.12, released in October 2023",
      "javascript features": "Modern JavaScript includes async/await, destructuring, arrow functions, and modules",
      "machine learning": "Machine learning uses algorithms to learn patterns from data",
      "quantum computing": "Quantum computing uses quantum bits (qubits) for computation"
    };

    const key = Object.keys(mockData).find(k => query.toLowerCase().includes(k));
    return key ? mockData[key] : `General information about ${query}`;
  },
  {
    name: "search",
    description: "Search for factual information",
    schema: z.object({ query: z.string() })
  }
);

const calculatorTool = tool(
  async ({ expression }) => {
    console.log(`   🧮 Calculating: ${expression}`);
    try {
      const result = Function(`"use strict"; return (${expression})`)();
      return `${expression} = ${result}`;
    } catch (error) {
      return `Error: ${error.message}`;
    }
  },
  {
    name: "calculator",
    description: "Perform mathematical calculations",
    schema: z.object({ expression: z.string() })
  }
);

const factCheckerTool = tool(
  async ({ claim }) => {
    console.log(`   ✓ Fact checking: ${claim}`);

    // Simulated fact checking
    const facts = {
      "python 3.12": "TRUE - Python 3.12 was released in October 2023",
      "javascript": "TRUE - These are standard JavaScript features",
      "quantum": "TRUE - Qubits are the basic unit of quantum information"
    };

    const key = Object.keys(facts).find(k => claim.toLowerCase().includes(k));
    return key ? facts[key] : "UNVERIFIED - Could not verify this claim";
  },
  {
    name: "fact_checker",
    description: "Verify factual claims",
    schema: z.object({ claim: z.string() })
  }
);

const tools = [searchTool, calculatorTool, factCheckerTool];

// ============================================================================
// LAYER 3: STATE
// ============================================================================

class CombinedState {
  question = "";
  answer = "";
  toolCalls = [];
  toolResults = [];
  critiqueScore = 0;
  critiqueFeedback = "";
  isApproved = false;
  iteration = 0;
  maxIterations = 5;
  phase = "reasoning"; // reasoning, critique, revision
}

// ============================================================================
// LAYER 4: AGENT NODES
// ============================================================================

async function reasoningNode(state) {
  console.log(`\n💭 REASONING NODE - Iteration ${state.iteration + 1}`);

  const llm = new ChatOpenAI({
    modelName: "gpt-4o-mini",
    temperature: 0.2
  }).bindTools(tools);

  const toolHistory = state.toolResults.length > 0
    ? state.toolResults.map(r => `${r.tool}: ${r.result}`).join("\n")
    : "No tools used yet";

  const prompt = ChatPromptTemplate.fromTemplate(REACT_REASONING_PROMPT);
  const chain = prompt.pipe(llm);

  const response = await chain.invoke({
    question: state.question,
    tool_history: toolHistory
  });

  const toolCalls = response.tool_calls || [];
  const answer = response.content || "";

  console.log(`   ${toolCalls.length > 0 ? "🔧 Using tools" : "💬 Generated answer"}`);

  return {
    ...state,
    answer: answer,
    toolCalls: toolCalls,
    phase: toolCalls.length > 0 ? "tool_execution" : "critique"
  };
}

async function toolExecutionNode(state) {
  console.log("\n🔧 TOOL EXECUTION NODE");

  const results = [];

  for (const toolCall of state.toolCalls) {
    const tool = tools.find(t => t.name === toolCall.name);
    if (tool) {
      const result = await tool.invoke(toolCall.args);
      results.push({
        tool: toolCall.name,
        args: toolCall.args,
        result: result
      });
    }
  }

  console.log(`   ✅ Executed ${results.length} tool(s)`);

  return {
    ...state,
    toolResults: [...state.toolResults, ...results],
    toolCalls: [],
    phase: "reasoning"
  };
}

async function critiqueNode(state) {
  console.log("\n🔍 CRITIQUE NODE");

  const llm = new ChatOpenAI({
    modelName: "gpt-4o-mini",
    temperature: 0.3
  });

  const toolHistory = state.toolResults
    .map(r => `${r.tool}(${JSON.stringify(r.args)}): ${r.result}`)
    .join("\n");

  const prompt = ChatPromptTemplate.fromTemplate(CRITIC_PROMPT);
  const chain = prompt.pipe(llm);

  const response = await chain.invoke({
    question: state.question,
    tool_history: toolHistory || "No tools used",
    answer: state.answer
  });

  const evaluation = response.content;

  // Parse score
  const scoreMatch = evaluation.match(/SCORE:\s*(\d+)/);
  const score = scoreMatch ? parseInt(scoreMatch[1]) : 0;

  // Check approval
  const isApproved = evaluation.includes("APPROVED") || score >= 8;

  // Extract feedback
  const feedbackMatch = evaluation.match(/FEEDBACK:\s*([\s\S]*?)(?=\n\n|$)/);
  const feedback = feedbackMatch ? feedbackMatch[1].trim() : evaluation;

  console.log(`   Score: ${score}/10 ${isApproved ? "✅" : "⚠️"}`);

  return {
    ...state,
    critiqueScore: score,
    critiqueFeedback: feedback,
    isApproved: isApproved,
    iteration: state.iteration + 1,
    phase: isApproved ? "complete" : "revision"
  };
}

async function revisionNode(state) {
  console.log("\n✏️ REVISION NODE");

  const llm = new ChatOpenAI({
    modelName: "gpt-4o-mini",
    temperature: 0.4
  }).bindTools(tools);

  const toolHistory = state.toolResults
    .map(r => `${r.tool}: ${r.result}`)
    .join("\n");

  const prompt = ChatPromptTemplate.fromTemplate(REVISION_PROMPT);
  const chain = prompt.pipe(llm);

  const response = await chain.invoke({
    question: state.question,
    previous_answer: state.answer,
    feedback: state.critiqueFeedback,
    tool_history: toolHistory
  });

  const toolCalls = response.tool_calls || [];
  const revisedAnswer = response.content || state.answer;

  console.log("   ✅ Revision complete");

  return {
    ...state,
    answer: revisedAnswer,
    toolCalls: toolCalls,
    phase: toolCalls.length > 0 ? "tool_execution" : "critique"
  };
}

// ============================================================================
// LAYER 5: GRAPH
// ============================================================================

function routeByPhase(state) {
  if (state.phase === "complete") {
    return "end";
  }

  if (state.iteration >= state.maxIterations) {
    console.log("⚠️ Max iterations reached");
    return "end";
  }

  const routes = {
    "reasoning": "reasoning",
    "tool_execution": "tools",
    "critique": "critique",
    "revision": "revision"
  };

  return routes[state.phase] || "reasoning";
}

function createCombinedGraph() {
  const workflow = new StateGraph({
    channels: {
      question: null,
      answer: null,
      toolCalls: null,
      toolResults: null,
      critiqueScore: null,
      critiqueFeedback: null,
      isApproved: null,
      iteration: null,
      maxIterations: null,
      phase: null
    }
  });

  // Add nodes
  workflow.addNode("reasoning", reasoningNode);
  workflow.addNode("tools", toolExecutionNode);
  workflow.addNode("critique", critiqueNode);
  workflow.addNode("revision", revisionNode);

  // Set entry point
  workflow.setEntryPoint("reasoning");

  // Add conditional routing
  workflow.addConditionalEdges(
    "reasoning",
    routeByPhase,
    {
      reasoning: "reasoning",
      tools: "tools",
      critique: "critique",
      end: END
    }
  );

  workflow.addConditionalEdges(
    "tools",
    routeByPhase,
    {
      reasoning: "reasoning",
      critique: "critique"
    }
  );

  workflow.addConditionalEdges(
    "critique",
    routeByPhase,
    {
      revision: "revision",
      end: END
    }
  );

  workflow.addConditionalEdges(
    "revision",
    routeByPhase,
    {
      tools: "tools",
      critique: "critique",
      reasoning: "reasoning"
    }
  );

  return workflow.compile();
}

// ============================================================================
// EXAMPLE USAGE
// ============================================================================

async function runExample() {
  console.log("=" .repeat(80));
  console.log("🚀 Combined ReAct + Reflection Example");
  console.log("=" .repeat(80));

  const graph = createCombinedGraph();

  const questions = [
    "What is the latest version of Python and what are its key features?",
    "Calculate the compound interest on $1000 at 5% for 3 years and verify the calculation is correct",
    "What is quantum computing and is it currently being used commercially?"
  ];

  for (const question of questions) {
    console.log("\n" + "=" .repeat(80));
    console.log(`❓ Question: ${question}`);
    console.log("=" .repeat(80));

    const initialState = {
      question: question,
      answer: "",
      toolCalls: [],
      toolResults: [],
      critiqueScore: 0,
      critiqueFeedback: "",
      isApproved: false,
      iteration: 0,
      maxIterations: 5,
      phase: "reasoning"
    };

    const result = await graph.invoke(initialState);

    console.log("\n" + "=" .repeat(80));
    console.log("📊 SUMMARY:");
    console.log("=" .repeat(80));
    console.log(`Iterations: ${result.iteration}`);
    console.log(`Final Score: ${result.critiqueScore}/10`);
    console.log(`Tools Used: ${result.toolResults.map(r => r.tool).join(", ")}`);
    console.log("\n" + "=" .repeat(80));
    console.log("✅ FINAL ANSWER:");
    console.log("=" .repeat(80));
    console.log(result.answer);
    console.log("\n");
  }
}

// Run if this is the main module
if (import.meta.url === `file:///${process.argv[1].replace(/\\/g, '/')}`)) {
  runExample().catch(console.error);
}

export { createCombinedGraph };
