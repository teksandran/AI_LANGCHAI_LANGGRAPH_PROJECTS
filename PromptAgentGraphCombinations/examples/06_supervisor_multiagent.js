/**
 * Example 6: Supervisor Agent with Multi-Agent Coordination (BONUS)
 *
 * Purpose: Centralized task decomposition and agent coordination
 * Use Case: Hierarchical multi-agent systems, team coordination
 *
 * This implementation demonstrates:
 * - Supervisor pattern for agent coordination
 * - Task decomposition and delegation
 * - Multi-agent collaboration
 * - Result aggregation from multiple agents
 */

import { ChatOpenAI } from "@langchain/openai";
import { ChatPromptTemplate } from "@langchain/core/prompts";
import { StateGraph, END } from "@langchain/langgraph";
import dotenv from "dotenv";

dotenv.config();

// ============================================================================
// LAYER 1: PROMPTS
// ============================================================================

const SUPERVISOR_PROMPT = `You are a supervisor managing a team of specialized agents.

Available agents:
- researcher: Gathers information and facts
- analyst: Analyzes data and provides insights
- writer: Creates well-written content
- reviewer: Reviews and critiques output

Task: {task}

Previous work completed:
{completed_work}

Decide what to do next:
1. If task is complete, respond with: FINISH: [summary]
2. If you need an agent to work, respond with: DELEGATE: [agent_name] - [specific instruction]

Decision:`;

const RESEARCHER_PROMPT = `You are a research specialist. Your job is to gather relevant information and facts.

Task from supervisor: {instruction}

Context from previous agents:
{context}

Conduct research and provide factual findings. Be thorough and cite sources when possible.

Research findings:`;

const ANALYST_PROMPT = `You are a data analyst. Your job is to analyze information and provide insights.

Task from supervisor: {instruction}

Data to analyze:
{context}

Analyze the data and provide key insights, patterns, and recommendations.

Analysis:`;

const WRITER_PROMPT = `You are a professional writer. Your job is to create clear, engaging content.

Task from supervisor: {instruction}

Information to work with:
{context}

Create well-structured, engaging content based on the information provided.

Written content:`;

const REVIEWER_PROMPT = `You are a quality reviewer. Your job is to review work and provide constructive feedback.

Task from supervisor: {instruction}

Content to review:
{context}

Review the content for accuracy, clarity, completeness, and quality. Provide specific feedback.

Review:`;

// ============================================================================
// LAYER 2: STATE
// ============================================================================

class SupervisorState {
  task = "";
  currentAgent = "";
  agentOutputs = {};
  completedAgents = [];
  finalOutput = "";
  isComplete = false;
  iterations = 0;
  maxIterations = 10;
}

// ============================================================================
// LAYER 3: AGENT NODES
// ============================================================================

async function supervisorNode(state) {
  console.log(`\n👔 SUPERVISOR - Iteration ${state.iterations + 1}`);

  const llm = new ChatOpenAI({
    modelName: "gpt-4o-mini",
    temperature: 0.3
  });

  const completedWork = state.completedAgents.length > 0
    ? state.completedAgents.map(agent =>
        `${agent}: ${state.agentOutputs[agent]?.substring(0, 200)}...`
      ).join("\n\n")
    : "No work completed yet";

  const prompt = ChatPromptTemplate.fromTemplate(SUPERVISOR_PROMPT);
  const chain = prompt.pipe(llm);

  const response = await chain.invoke({
    task: state.task,
    completed_work: completedWork
  });

  const decision = response.content.trim();
  console.log(`   Decision: ${decision.substring(0, 100)}...`);

  // Parse decision
  if (decision.startsWith("FINISH:")) {
    const summary = decision.replace("FINISH:", "").trim();
    console.log("   ✅ Task marked as complete");
    return {
      ...state,
      isComplete: true,
      finalOutput: summary,
      iterations: state.iterations + 1
    };
  }

  if (decision.startsWith("DELEGATE:")) {
    const delegation = decision.replace("DELEGATE:", "").trim();
    const [agent, ...instructionParts] = delegation.split("-");
    const agentName = agent.trim().toLowerCase();
    const instruction = instructionParts.join("-").trim();

    console.log(`   🎯 Delegating to: ${agentName}`);
    console.log(`   📋 Instruction: ${instruction.substring(0, 100)}...`);

    return {
      ...state,
      currentAgent: agentName,
      agentOutputs: {
        ...state.agentOutputs,
        [agentName + "_instruction"]: instruction
      },
      iterations: state.iterations + 1
    };
  }

  // Default: complete if unclear
  return {
    ...state,
    isComplete: true,
    finalOutput: "Task completed with available work",
    iterations: state.iterations + 1
  };
}

async function researcherNode(state) {
  console.log("\n🔍 RESEARCHER AGENT");

  const llm = new ChatOpenAI({
    modelName: "gpt-4o-mini",
    temperature: 0.5
  });

  const instruction = state.agentOutputs["researcher_instruction"] || state.task;
  const context = Object.entries(state.agentOutputs)
    .filter(([key]) => !key.includes("instruction"))
    .map(([agent, output]) => `${agent}: ${output}`)
    .join("\n\n");

  const prompt = ChatPromptTemplate.fromTemplate(RESEARCHER_PROMPT);
  const chain = prompt.pipe(llm);

  const response = await chain.invoke({
    instruction: instruction,
    context: context || "No previous context"
  });

  console.log("   ✅ Research completed");

  return {
    ...state,
    agentOutputs: {
      ...state.agentOutputs,
      researcher: response.content
    },
    completedAgents: [...state.completedAgents, "researcher"],
    currentAgent: ""
  };
}

async function analystNode(state) {
  console.log("\n📊 ANALYST AGENT");

  const llm = new ChatOpenAI({
    modelName: "gpt-4o-mini",
    temperature: 0.4
  });

  const instruction = state.agentOutputs["analyst_instruction"] || state.task;
  const context = Object.entries(state.agentOutputs)
    .filter(([key]) => !key.includes("instruction"))
    .map(([agent, output]) => `${agent}: ${output}`)
    .join("\n\n");

  const prompt = ChatPromptTemplate.fromTemplate(ANALYST_PROMPT);
  const chain = prompt.pipe(llm);

  const response = await chain.invoke({
    instruction: instruction,
    context: context || "No data to analyze"
  });

  console.log("   ✅ Analysis completed");

  return {
    ...state,
    agentOutputs: {
      ...state.agentOutputs,
      analyst: response.content
    },
    completedAgents: [...state.completedAgents, "analyst"],
    currentAgent: ""
  };
}

async function writerNode(state) {
  console.log("\n✍️ WRITER AGENT");

  const llm = new ChatOpenAI({
    modelName: "gpt-4o-mini",
    temperature: 0.7
  });

  const instruction = state.agentOutputs["writer_instruction"] || state.task;
  const context = Object.entries(state.agentOutputs)
    .filter(([key]) => !key.includes("instruction"))
    .map(([agent, output]) => `${agent}: ${output}`)
    .join("\n\n");

  const prompt = ChatPromptTemplate.fromTemplate(WRITER_PROMPT);
  const chain = prompt.pipe(llm);

  const response = await chain.invoke({
    instruction: instruction,
    context: context || "No information provided"
  });

  console.log("   ✅ Writing completed");

  return {
    ...state,
    agentOutputs: {
      ...state.agentOutputs,
      writer: response.content
    },
    completedAgents: [...state.completedAgents, "writer"],
    currentAgent: ""
  };
}

async function reviewerNode(state) {
  console.log("\n🔎 REVIEWER AGENT");

  const llm = new ChatOpenAI({
    modelName: "gpt-4o-mini",
    temperature: 0.3
  });

  const instruction = state.agentOutputs["reviewer_instruction"] || state.task;
  const context = Object.entries(state.agentOutputs)
    .filter(([key]) => !key.includes("instruction"))
    .map(([agent, output]) => `${agent}: ${output}`)
    .join("\n\n");

  const prompt = ChatPromptTemplate.fromTemplate(REVIEWER_PROMPT);
  const chain = prompt.pipe(llm);

  const response = await chain.invoke({
    instruction: instruction,
    context: context || "No content to review"
  });

  console.log("   ✅ Review completed");

  return {
    ...state,
    agentOutputs: {
      ...state.agentOutputs,
      reviewer: response.content
    },
    completedAgents: [...state.completedAgents, "reviewer"],
    currentAgent: ""
  };
}

// ============================================================================
// LAYER 4: GRAPH
// ============================================================================

function routeToAgent(state) {
  if (state.isComplete) {
    return "end";
  }

  if (state.iterations >= state.maxIterations) {
    console.log("⚠️ Max iterations reached");
    return "end";
  }

  const agent = state.currentAgent;

  if (!agent) {
    return "supervisor";
  }

  const validAgents = ["researcher", "analyst", "writer", "reviewer"];
  if (validAgents.includes(agent)) {
    return agent;
  }

  return "supervisor";
}

function createSupervisorGraph() {
  const workflow = new StateGraph({
    channels: {
      task: null,
      currentAgent: null,
      agentOutputs: null,
      completedAgents: null,
      finalOutput: null,
      isComplete: null,
      iterations: null,
      maxIterations: null
    }
  });

  // Add nodes
  workflow.addNode("supervisor", supervisorNode);
  workflow.addNode("researcher", researcherNode);
  workflow.addNode("analyst", analystNode);
  workflow.addNode("writer", writerNode);
  workflow.addNode("reviewer", reviewerNode);

  // Set entry point
  workflow.setEntryPoint("supervisor");

  // Conditional routing from supervisor
  workflow.addConditionalEdges(
    "supervisor",
    routeToAgent,
    {
      researcher: "researcher",
      analyst: "analyst",
      writer: "writer",
      reviewer: "reviewer",
      supervisor: "supervisor",
      end: END
    }
  );

  // All agents return to supervisor
  workflow.addEdge("researcher", "supervisor");
  workflow.addEdge("analyst", "supervisor");
  workflow.addEdge("writer", "supervisor");
  workflow.addEdge("reviewer", "supervisor");

  return workflow.compile();
}

// ============================================================================
// EXAMPLE USAGE
// ============================================================================

async function runExample() {
  console.log("=" .repeat(80));
  console.log("🚀 Supervisor Multi-Agent System Example");
  console.log("=" .repeat(80));

  const graph = createSupervisorGraph();

  const tasks = [
    "Research the benefits of GraphQL and write a brief article about it",
    "Analyze the pros and cons of microservices architecture and create a summary"
  ];

  for (const task of tasks) {
    console.log("\n" + "=" .repeat(80));
    console.log(`📋 Task: ${task}`);
    console.log("=" .repeat(80));

    const initialState = {
      task: task,
      currentAgent: "",
      agentOutputs: {},
      completedAgents: [],
      finalOutput: "",
      isComplete: false,
      iterations: 0,
      maxIterations: 10
    };

    const result = await graph.invoke(initialState);

    console.log("\n" + "=" .repeat(80));
    console.log("📊 EXECUTION SUMMARY:");
    console.log("=" .repeat(80));
    console.log(`Agents used: ${result.completedAgents.join(" → ")}`);
    console.log(`Total iterations: ${result.iterations}`);
    console.log("\n" + "=" .repeat(80));
    console.log("✅ FINAL OUTPUT:");
    console.log("=" .repeat(80));
    console.log(result.finalOutput);

    if (result.agentOutputs.writer) {
      console.log("\n📝 WRITTEN CONTENT:");
      console.log("=" .repeat(80));
      console.log(result.agentOutputs.writer);
    }

    console.log("\n");
  }
}

// Run if this is the main module
if (import.meta.url === `file:///${process.argv[1].replace(/\\/g, '/')}`)) {
  runExample().catch(console.error);
}

export { createSupervisorGraph, SUPERVISOR_PROMPT };
