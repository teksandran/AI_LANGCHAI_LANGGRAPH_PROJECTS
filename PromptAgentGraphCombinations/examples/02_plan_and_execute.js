/**
 * Example 2: PlanPrompt + PlanAndExecuteAgent + PlanAndExecuteGraph
 *
 * Purpose: Separates goal planning from execution for multi-step objectives
 * Use Case: Long-horizon tasks like travel planning, workflow automation
 *
 * This implementation demonstrates:
 * - Separate planning and execution phases
 * - Multi-step goal decomposition
 * - Sequential task execution with state tracking
 * - Plan refinement based on execution results
 */

import { ChatOpenAI } from "@langchain/openai";
import { ChatPromptTemplate } from "@langchain/core/prompts";
import { StateGraph, END } from "@langchain/langgraph";
import { tool } from "@langchain/core/tools";
import { z } from "zod";
import dotenv from "dotenv";

dotenv.config();

// ============================================================================
// LAYER 1: PROMPTS - Planning and Execution Prompts
// ============================================================================

const PLANNER_PROMPT = `You are an expert planning AI. Your job is to break down complex goals into actionable steps.

Given a goal, create a detailed step-by-step plan. Each step should:
1. Be specific and actionable
2. Depend on previous steps when necessary
3. Have a clear outcome

Goal: {goal}

Previous execution results (if any):
{execution_results}

Provide your plan as a numbered list of steps. If this is a replan, adjust based on the execution results.

Format your response as:
PLAN:
1. [First step]
2. [Second step]
...

If the goal is already achieved based on execution results, respond with:
COMPLETE: [summary of achievement]`;

const EXECUTOR_PROMPT = `You are an expert executor AI. Your job is to execute individual steps from a plan.

Current step to execute: {current_step}

Context from previous steps:
{context}

Available tools:
{tools}

Execute this step and provide the result. Be specific about what you did and what the outcome was.

If you need to use a tool, indicate which tool and why.
If the step is complete, provide a clear summary of the result.`;

// ============================================================================
// LAYER 2: TOOLS - Execution Tools
// ============================================================================

const webSearchTool = tool(
  async ({ query }) => {
    console.log(`🔍 Web Search: ${query}`);
    // Simulated search results
    const mockResults = {
      "best hotels in Paris": "Top hotels: Hotel Le Bristol, The Ritz Paris, Four Seasons George V",
      "flight prices": "Average flight prices: $400-$800 depending on season",
      "weather forecast": "Weather: Mostly sunny, 68-75°F this week",
      "restaurant recommendations": "Top restaurants: Le Jules Verne, L'Ambroisie, Septime"
    };

    const key = Object.keys(mockResults).find(k => query.toLowerCase().includes(k));
    return key ? mockResults[key] : `Search results for "${query}": Found general information.`;
  },
  {
    name: "web_search",
    description: "Search the web for information",
    schema: z.object({
      query: z.string().describe("Search query")
    })
  }
);

const bookingTool = tool(
  async ({ item_type, details }) => {
    console.log(`📅 Booking: ${item_type} - ${details}`);
    return `Successfully created booking placeholder for ${item_type}: ${details}. Confirmation: BK${Math.random().toString(36).substring(7).toUpperCase()}`;
  },
  {
    name: "booking",
    description: "Create a booking for hotels, flights, or activities",
    schema: z.object({
      item_type: z.enum(["hotel", "flight", "activity"]).describe("Type of booking"),
      details: z.string().describe("Booking details")
    })
  }
);

const calculatorTool = tool(
  async ({ operation, values }) => {
    console.log(`🧮 Calculate: ${operation} on ${values}`);
    const nums = values.map(Number);
    let result;

    switch (operation) {
      case "sum":
        result = nums.reduce((a, b) => a + b, 0);
        break;
      case "average":
        result = nums.reduce((a, b) => a + b, 0) / nums.length;
        break;
      case "max":
        result = Math.max(...nums);
        break;
      case "min":
        result = Math.min(...nums);
        break;
      default:
        result = nums[0];
    }

    return `${operation} of ${values} = ${result}`;
  },
  {
    name: "calculator",
    description: "Perform calculations on numbers",
    schema: z.object({
      operation: z.enum(["sum", "average", "max", "min"]).describe("Type of calculation"),
      values: z.array(z.number()).describe("Numbers to calculate")
    })
  }
);

const executorTools = [webSearchTool, bookingTool, calculatorTool];

// ============================================================================
// LAYER 3: STATE - Plan and Execute State
// ============================================================================

class PlanExecuteState {
  goal = "";
  plan = [];
  currentStepIndex = 0;
  executionResults = [];
  isComplete = false;
  finalSummary = "";
}

// ============================================================================
// LAYER 4: AGENT NODES - Planner and Executor
// ============================================================================

async function plannerNode(state) {
  console.log("\n📋 PLANNER NODE");

  const llm = new ChatOpenAI({
    modelName: "gpt-4o-mini",
    temperature: 0.7
  });

  const prompt = ChatPromptTemplate.fromTemplate(PLANNER_PROMPT);
  const chain = prompt.pipe(llm);

  const executionContext = state.executionResults.length > 0
    ? state.executionResults.map((r, i) => `Step ${i + 1}: ${r}`).join("\n")
    : "No previous execution results";

  const response = await chain.invoke({
    goal: state.goal,
    execution_results: executionContext
  });

  const content = response.content;

  // Check if goal is complete
  if (content.includes("COMPLETE:")) {
    const summary = content.replace("COMPLETE:", "").trim();
    console.log("✅ Goal marked as complete by planner");
    return {
      ...state,
      isComplete: true,
      finalSummary: summary
    };
  }

  // Parse plan
  const planMatch = content.match(/PLAN:\s*([\s\S]*)/);
  if (!planMatch) {
    console.log("⚠️ Could not parse plan, using raw response");
    return {
      ...state,
      plan: [content],
      currentStepIndex: 0
    };
  }

  const planText = planMatch[1];
  const steps = planText
    .split("\n")
    .filter(line => line.trim().match(/^\d+\./))
    .map(line => line.replace(/^\d+\.\s*/, "").trim());

  console.log(`📝 Created plan with ${steps.length} steps:`);
  steps.forEach((step, i) => console.log(`   ${i + 1}. ${step}`));

  return {
    ...state,
    plan: steps,
    currentStepIndex: 0
  };
}

async function executorNode(state) {
  const stepIndex = state.currentStepIndex;
  const currentStep = state.plan[stepIndex];

  console.log(`\n⚙️ EXECUTOR NODE - Step ${stepIndex + 1}/${state.plan.length}`);
  console.log(`   Executing: ${currentStep}`);

  const llm = new ChatOpenAI({
    modelName: "gpt-4o-mini",
    temperature: 0
  }).bindTools(executorTools);

  const context = state.executionResults.length > 0
    ? state.executionResults.join("\n")
    : "No previous results";

  const toolsList = executorTools.map(t => `- ${t.name}: ${t.description}`).join("\n");

  const prompt = ChatPromptTemplate.fromTemplate(EXECUTOR_PROMPT);
  const chain = prompt.pipe(llm);

  const response = await chain.invoke({
    current_step: currentStep,
    context: context,
    tools: toolsList
  });

  // Execute any tool calls
  let result = response.content || "";
  const toolCalls = response.tool_calls || [];

  if (toolCalls.length > 0) {
    console.log(`   🔧 Using ${toolCalls.length} tool(s)`);

    for (const toolCall of toolCalls) {
      const tool = executorTools.find(t => t.name === toolCall.name);
      if (tool) {
        const toolResult = await tool.invoke(toolCall.args);
        result += `\nTool ${toolCall.name} result: ${toolResult}`;
      }
    }
  }

  console.log(`   ✅ Step result: ${result.substring(0, 100)}...`);

  return {
    ...state,
    executionResults: [...state.executionResults, `Step ${stepIndex + 1}: ${result}`],
    currentStepIndex: stepIndex + 1
  };
}

// ============================================================================
// LAYER 5: GRAPH - Plan and Execute Graph
// ============================================================================

function shouldContinue(state) {
  // If marked complete, end
  if (state.isComplete) {
    console.log("🏁 Plan marked as complete");
    return "end";
  }

  // If no plan yet, need to plan
  if (!state.plan || state.plan.length === 0) {
    return "plan";
  }

  // If all steps executed, replan to check completion
  if (state.currentStepIndex >= state.plan.length) {
    console.log("🔄 All steps executed, checking for completion...");
    return "replan";
  }

  // Continue executing steps
  return "execute";
}

function createPlanAndExecuteGraph() {
  const workflow = new StateGraph({
    channels: {
      goal: null,
      plan: null,
      currentStepIndex: null,
      executionResults: null,
      isComplete: null,
      finalSummary: null
    }
  });

  // Add nodes
  workflow.addNode("planner", plannerNode);
  workflow.addNode("executor", executorNode);

  // Set entry point
  workflow.setEntryPoint("planner");

  // Add conditional edges
  workflow.addConditionalEdges(
    "planner",
    shouldContinue,
    {
      execute: "executor",
      end: END
    }
  );

  workflow.addConditionalEdges(
    "executor",
    shouldContinue,
    {
      execute: "executor",
      replan: "planner",
      end: END
    }
  );

  return workflow.compile();
}

// ============================================================================
// EXAMPLE USAGE
// ============================================================================

async function runExample() {
  console.log("=" .repeat(80));
  console.log("🚀 Plan and Execute Agent Example");
  console.log("=" .repeat(80));

  const graph = createPlanAndExecuteGraph();

  const goals = [
    "Plan a 3-day trip to Paris including hotel, flights, and top attractions",
    "Calculate the total budget needed for: hotel $200/night for 3 nights, flights $600, and activities $150/day"
  ];

  for (const goal of goals) {
    console.log("\n" + "=" .repeat(80));
    console.log(`🎯 Goal: ${goal}`);
    console.log("=" .repeat(80));

    const initialState = {
      goal: goal,
      plan: [],
      currentStepIndex: 0,
      executionResults: [],
      isComplete: false,
      finalSummary: ""
    };

    const result = await graph.invoke(initialState);

    console.log("\n" + "=" .repeat(80));
    console.log("📊 FINAL SUMMARY:");
    console.log("=" .repeat(80));
    if (result.finalSummary) {
      console.log(result.finalSummary);
    } else {
      console.log("Execution completed. Results:");
      result.executionResults.forEach(r => console.log(`  - ${r}`));
    }
    console.log("\n");
  }
}

// Run if this is the main module
if (import.meta.url === `file:///${process.argv[1].replace(/\\/g, '/')}`)) {
  runExample().catch(console.error);
}

export { createPlanAndExecuteGraph, PLANNER_PROMPT, EXECUTOR_PROMPT };
