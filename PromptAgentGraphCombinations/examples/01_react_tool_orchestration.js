/**
 * Example 1: ReActPrompt + ReActAgent + ToolOrchestrationGraph
 *
 * Purpose: Natural reasoning-action loop with tool orchestration
 * Use Case: Action-oriented assistants (search, calculator, data fetcher)
 *
 * This implementation demonstrates:
 * - ReAct (Reasoning + Acting) pattern
 * - Tool calling with multiple tools
 * - State management in LangGraph
 * - Orchestration of tools based on agent decisions
 */

import { ChatOpenAI } from "@langchain/openai";
import { ChatPromptTemplate } from "@langchain/core/prompts";
import { StateGraph, END } from "@langchain/langgraph";
import { tool } from "@langchain/core/tools";
import { z } from "zod";
import dotenv from "dotenv";

dotenv.config();

// ============================================================================
// LAYER 1: PROMPTS - ReAct Prompt Template
// ============================================================================

const REACT_PROMPT = `You are a helpful AI assistant that can reason and take actions using tools.

Follow this pattern:
1. Thought: Think about what you need to do
2. Action: Choose a tool to use (if needed)
3. Observation: See the result of the action
4. Answer: Provide the final answer when you have enough information

Available tools:
- search: Search for information online
- calculator: Perform mathematical calculations
- get_current_time: Get the current time

Current conversation:
{messages}

Remember to think step by step and use tools when necessary.`;

// ============================================================================
// LAYER 2: TOOLS - Tool Definitions
// ============================================================================

const searchTool = tool(
  async ({ query }) => {
    // Simulated search - in production, use Tavily, SerpAPI, etc.
    console.log(`🔍 Searching for: ${query}`);

    const simulatedResults = {
      "weather": "The weather is sunny and 72°F",
      "capital of France": "Paris is the capital of France",
      "latest AI news": "Latest AI developments include advances in LLMs and multimodal models"
    };

    const result = Object.keys(simulatedResults).find(key =>
      query.toLowerCase().includes(key)
    );

    return result
      ? simulatedResults[result]
      : `Search results for "${query}": No specific results found. Try being more specific.`;
  },
  {
    name: "search",
    description: "Search for information online. Use this when you need current information or facts.",
    schema: z.object({
      query: z.string().describe("The search query")
    })
  }
);

const calculatorTool = tool(
  async ({ expression }) => {
    console.log(`🧮 Calculating: ${expression}`);
    try {
      // Simple eval for demo - in production use a proper math parser
      const result = Function(`"use strict"; return (${expression})`)();
      return `The result of ${expression} is ${result}`;
    } catch (error) {
      return `Error calculating ${expression}: ${error.message}`;
    }
  },
  {
    name: "calculator",
    description: "Perform mathematical calculations. Input should be a valid mathematical expression.",
    schema: z.object({
      expression: z.string().describe("Mathematical expression to evaluate")
    })
  }
);

const getCurrentTimeTool = tool(
  async () => {
    console.log(`⏰ Getting current time`);
    return `Current time: ${new Date().toLocaleString()}`;
  },
  {
    name: "get_current_time",
    description: "Get the current date and time",
    schema: z.object({})
  }
);

const tools = [searchTool, calculatorTool, getCurrentTimeTool];

// ============================================================================
// LAYER 3: AGENT STATE - Define the state structure
// ============================================================================

class AgentState {
  messages = [];
  iterations = 0;
  maxIterations = 5;
}

// ============================================================================
// LAYER 4: AGENT NODES - ReAct Agent Implementation
// ============================================================================

async function reasoningNode(state) {
  console.log("\n💭 Reasoning Node - Iteration", state.iterations + 1);

  const llm = new ChatOpenAI({
    modelName: "gpt-4o-mini",
    temperature: 0
  }).bindTools(tools);

  const prompt = ChatPromptTemplate.fromTemplate(REACT_PROMPT);
  const chain = prompt.pipe(llm);

  const response = await chain.invoke({
    messages: state.messages.map(m => `${m.role}: ${m.content}`).join("\n")
  });

  console.log("🤖 Agent response:", response.content || "Using tool");

  return {
    ...state,
    messages: [...state.messages, {
      role: "assistant",
      content: response.content || "",
      toolCalls: response.tool_calls || []
    }],
    iterations: state.iterations + 1
  };
}

async function toolExecutionNode(state) {
  console.log("\n🔧 Tool Execution Node");

  const lastMessage = state.messages[state.messages.length - 1];
  const toolCalls = lastMessage.toolCalls || [];

  if (toolCalls.length === 0) {
    return state;
  }

  const toolResults = [];

  for (const toolCall of toolCalls) {
    const tool = tools.find(t => t.name === toolCall.name);

    if (tool) {
      try {
        const result = await tool.invoke(toolCall.args);
        toolResults.push({
          role: "tool",
          name: toolCall.name,
          content: result
        });
        console.log(`✅ ${toolCall.name} result:`, result);
      } catch (error) {
        toolResults.push({
          role: "tool",
          name: toolCall.name,
          content: `Error: ${error.message}`
        });
        console.error(`❌ ${toolCall.name} error:`, error.message);
      }
    }
  }

  return {
    ...state,
    messages: [...state.messages, ...toolResults]
  };
}

// ============================================================================
// LAYER 5: GRAPH - ToolOrchestrationGraph
// ============================================================================

function shouldContinue(state) {
  const lastMessage = state.messages[state.messages.length - 1];

  // Stop if max iterations reached
  if (state.iterations >= state.maxIterations) {
    console.log("⚠️ Max iterations reached");
    return "end";
  }

  // Continue if there are tool calls to execute
  if (lastMessage.toolCalls && lastMessage.toolCalls.length > 0) {
    return "tools";
  }

  // End if assistant provided a final answer
  if (lastMessage.role === "assistant" && lastMessage.content) {
    return "end";
  }

  return "continue";
}

function createReActGraph() {
  const workflow = new StateGraph({
    channels: {
      messages: null,
      iterations: null,
      maxIterations: null
    }
  });

  // Add nodes
  workflow.addNode("reasoning", reasoningNode);
  workflow.addNode("tools", toolExecutionNode);

  // Set entry point
  workflow.setEntryPoint("reasoning");

  // Add edges
  workflow.addConditionalEdges(
    "reasoning",
    shouldContinue,
    {
      tools: "tools",
      continue: "reasoning",
      end: END
    }
  );

  workflow.addEdge("tools", "reasoning");

  return workflow.compile();
}

// ============================================================================
// EXAMPLE USAGE
// ============================================================================

async function runExample() {
  console.log("=" .repeat(80));
  console.log("🚀 ReAct Agent with Tool Orchestration Example");
  console.log("=" .repeat(80));

  const graph = createReActGraph();

  const queries = [
    "What is the capital of France?",
    "Calculate 25 * 47 + 120",
    "What time is it and what's 10 + 5?"
  ];

  for (const query of queries) {
    console.log("\n" + "=" .repeat(80));
    console.log(`📝 User Query: ${query}`);
    console.log("=" .repeat(80));

    const initialState = {
      messages: [{ role: "user", content: query }],
      iterations: 0,
      maxIterations: 5
    };

    const result = await graph.invoke(initialState);

    console.log("\n📊 Final Result:");
    const finalMessage = result.messages[result.messages.length - 1];
    console.log(finalMessage.content || "Task completed with tool usage");
    console.log("\n");
  }
}

// Run if this is the main module
if (import.meta.url === `file:///${process.argv[1].replace(/\\/g, '/')}`)) {
  runExample().catch(console.error);
}

export { createReActGraph, REACT_PROMPT, tools };
