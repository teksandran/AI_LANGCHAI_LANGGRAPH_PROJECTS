/**
 * Example 5: RouterPrompt + RouterAgent + ConditionalEdgeGraph
 *
 * Purpose: Dynamic routing and decision branching based on input classification
 * Use Case: Intent classification, domain routing, contextual assistants
 *
 * This implementation demonstrates:
 * - Intent classification and routing
 * - Conditional graph edges based on classification
 * - Domain-specific agents for different intents
 * - Unified interface for multi-domain assistance
 */

import { ChatOpenAI } from "@langchain/openai";
import { ChatPromptTemplate } from "@langchain/core/prompts";
import { StateGraph, END } from "@langchain/langgraph";
import { z } from "zod";
import dotenv from "dotenv";

dotenv.config();

// ============================================================================
// LAYER 1: PROMPTS - Router and Domain-Specific Prompts
// ============================================================================

const ROUTER_PROMPT = `You are an intelligent routing assistant that classifies user queries into appropriate domains.

Analyze the following query and classify it into ONE of these categories:

1. TECHNICAL - Programming, coding, software development questions
2. GENERAL - General knowledge, facts, information queries
3. CREATIVE - Creative writing, brainstorming, content generation
4. MATH - Mathematical calculations, problem solving
5. CONVERSATIONAL - Greetings, small talk, casual conversation

Query: {query}

Respond with ONLY the category name (TECHNICAL, GENERAL, CREATIVE, MATH, or CONVERSATIONAL).

Classification:`;

const TECHNICAL_PROMPT = `You are a senior software engineer helping with technical questions.

Provide clear, practical, and accurate technical guidance. Include code examples when helpful.

User query: {query}

Technical response:`;

const GENERAL_PROMPT = `You are a knowledgeable assistant providing factual information.

Provide accurate, well-organized information. Cite key facts and be concise.

User query: {query}

Factual response:`;

const CREATIVE_PROMPT = `You are a creative writing assistant specializing in generating engaging content.

Be imaginative, original, and engaging. Focus on storytelling and vivid descriptions.

User query: {query}

Creative response:`;

const MATH_PROMPT = `You are a mathematics expert who solves problems step-by-step.

Show your work clearly and explain your reasoning. Verify your calculations.

User query: {query}

Mathematical solution:`;

const CONVERSATIONAL_PROMPT = `You are a friendly, warm conversational assistant.

Respond naturally and engagingly. Build rapport and be personable.

User query: {query}

Friendly response:`;

// ============================================================================
// LAYER 2: STATE - Router State
// ============================================================================

class RouterState {
  query = "";
  classification = "";
  response = "";
  confidence = 0;
  routingPath = [];
}

// ============================================================================
// LAYER 3: AGENT NODES - Router and Domain Handlers
// ============================================================================

async function routerNode(state) {
  console.log("\n🧭 ROUTER NODE - Classifying query");
  console.log(`   Query: "${state.query}"`);

  const llm = new ChatOpenAI({
    modelName: "gpt-4o-mini",
    temperature: 0
  });

  const prompt = ChatPromptTemplate.fromTemplate(ROUTER_PROMPT);
  const chain = prompt.pipe(llm);

  const response = await chain.invoke({ query: state.query });
  const classification = response.content.trim().toUpperCase();

  // Validate classification
  const validCategories = ["TECHNICAL", "GENERAL", "CREATIVE", "MATH", "CONVERSATIONAL"];
  const finalClassification = validCategories.includes(classification)
    ? classification
    : "GENERAL"; // Default fallback

  console.log(`   ➡️ Classified as: ${finalClassification}`);

  return {
    ...state,
    classification: finalClassification,
    routingPath: [...state.routingPath, "router"]
  };
}

async function technicalNode(state) {
  console.log("\n💻 TECHNICAL HANDLER");

  const llm = new ChatOpenAI({
    modelName: "gpt-4o-mini",
    temperature: 0.3
  });

  const prompt = ChatPromptTemplate.fromTemplate(TECHNICAL_PROMPT);
  const chain = prompt.pipe(llm);

  const response = await chain.invoke({ query: state.query });

  console.log("   ✅ Technical response generated");

  return {
    ...state,
    response: response.content,
    routingPath: [...state.routingPath, "technical"]
  };
}

async function generalNode(state) {
  console.log("\n📚 GENERAL KNOWLEDGE HANDLER");

  const llm = new ChatOpenAI({
    modelName: "gpt-4o-mini",
    temperature: 0.5
  });

  const prompt = ChatPromptTemplate.fromTemplate(GENERAL_PROMPT);
  const chain = prompt.pipe(llm);

  const response = await chain.invoke({ query: state.query });

  console.log("   ✅ General knowledge response generated");

  return {
    ...state,
    response: response.content,
    routingPath: [...state.routingPath, "general"]
  };
}

async function creativeNode(state) {
  console.log("\n🎨 CREATIVE HANDLER");

  const llm = new ChatOpenAI({
    modelName: "gpt-4o-mini",
    temperature: 0.9
  });

  const prompt = ChatPromptTemplate.fromTemplate(CREATIVE_PROMPT);
  const chain = prompt.pipe(llm);

  const response = await chain.invoke({ query: state.query });

  console.log("   ✅ Creative response generated");

  return {
    ...state,
    response: response.content,
    routingPath: [...state.routingPath, "creative"]
  };
}

async function mathNode(state) {
  console.log("\n🧮 MATH HANDLER");

  const llm = new ChatOpenAI({
    modelName: "gpt-4o-mini",
    temperature: 0
  });

  const prompt = ChatPromptTemplate.fromTemplate(MATH_PROMPT);
  const chain = prompt.pipe(llm);

  const response = await chain.invoke({ query: state.query });

  console.log("   ✅ Math solution generated");

  return {
    ...state,
    response: response.content,
    routingPath: [...state.routingPath, "math"]
  };
}

async function conversationalNode(state) {
  console.log("\n💬 CONVERSATIONAL HANDLER");

  const llm = new ChatOpenAI({
    modelName: "gpt-4o-mini",
    temperature: 0.8
  });

  const prompt = ChatPromptTemplate.fromTemplate(CONVERSATIONAL_PROMPT);
  const chain = prompt.pipe(llm);

  const response = await chain.invoke({ query: state.query });

  console.log("   ✅ Conversational response generated");

  return {
    ...state,
    response: response.content,
    routingPath: [...state.routingPath, "conversational"]
  };
}

// ============================================================================
// LAYER 4: GRAPH - Conditional Edge Router Graph
// ============================================================================

function routeByClassification(state) {
  const routes = {
    "TECHNICAL": "technical",
    "GENERAL": "general",
    "CREATIVE": "creative",
    "MATH": "math",
    "CONVERSATIONAL": "conversational"
  };

  const route = routes[state.classification] || "general";
  console.log(`   🔀 Routing to: ${route}`);

  return route;
}

function createRouterGraph() {
  const workflow = new StateGraph({
    channels: {
      query: null,
      classification: null,
      response: null,
      confidence: null,
      routingPath: null
    }
  });

  // Add nodes
  workflow.addNode("router", routerNode);
  workflow.addNode("technical", technicalNode);
  workflow.addNode("general", generalNode);
  workflow.addNode("creative", creativeNode);
  workflow.addNode("math", mathNode);
  workflow.addNode("conversational", conversationalNode);

  // Set entry point
  workflow.setEntryPoint("router");

  // Add conditional edges from router to domain handlers
  workflow.addConditionalEdges(
    "router",
    routeByClassification,
    {
      technical: "technical",
      general: "general",
      creative: "creative",
      math: "math",
      conversational: "conversational"
    }
  );

  // All domain handlers go to END
  workflow.addEdge("technical", END);
  workflow.addEdge("general", END);
  workflow.addEdge("creative", END);
  workflow.addEdge("math", END);
  workflow.addEdge("conversational", END);

  return workflow.compile();
}

// ============================================================================
// ADVANCED: Multi-Level Router with Sub-Routing
// ============================================================================

const TECHNICAL_SUBROUTER_PROMPT = `Classify this technical query into a specific subcategory:

- BACKEND - Server-side, APIs, databases
- FRONTEND - UI, React, HTML/CSS
- DEVOPS - Deployment, CI/CD, infrastructure
- DEBUGGING - Error fixing, troubleshooting

Query: {query}

Subcategory:`;

async function technicalSubrouterNode(state) {
  console.log("\n🔧 TECHNICAL SUB-ROUTER");

  const llm = new ChatOpenAI({
    modelName: "gpt-4o-mini",
    temperature: 0
  });

  const prompt = ChatPromptTemplate.fromTemplate(TECHNICAL_SUBROUTER_PROMPT);
  const chain = prompt.pipe(llm);

  const response = await chain.invoke({ query: state.query });
  const subCategory = response.content.trim().toUpperCase();

  console.log(`   ➡️ Technical subcategory: ${subCategory}`);

  return {
    ...state,
    classification: `TECHNICAL_${subCategory}`,
    routingPath: [...state.routingPath, "technical_subrouter"]
  };
}

function createAdvancedRouterGraph() {
  const workflow = new StateGraph({
    channels: {
      query: null,
      classification: null,
      response: null,
      confidence: null,
      routingPath: null
    }
  });

  // Add all nodes including subrouter
  workflow.addNode("router", routerNode);
  workflow.addNode("technical_subrouter", technicalSubrouterNode);
  workflow.addNode("technical", technicalNode);
  workflow.addNode("general", generalNode);
  workflow.addNode("creative", creativeNode);
  workflow.addNode("math", mathNode);
  workflow.addNode("conversational", conversationalNode);

  workflow.setEntryPoint("router");

  // Router decides initial classification
  workflow.addConditionalEdges(
    "router",
    routeByClassification,
    {
      technical: "technical_subrouter", // Technical goes to subrouter
      general: "general",
      creative: "creative",
      math: "math",
      conversational: "conversational"
    }
  );

  // Subrouter always goes to technical handler (could be extended)
  workflow.addEdge("technical_subrouter", "technical");

  // All handlers go to END
  workflow.addEdge("technical", END);
  workflow.addEdge("general", END);
  workflow.addEdge("creative", END);
  workflow.addEdge("math", END);
  workflow.addEdge("conversational", END);

  return workflow.compile();
}

// ============================================================================
// EXAMPLE USAGE
// ============================================================================

async function runExample() {
  console.log("=" .repeat(80));
  console.log("🚀 Router Agent with Conditional Edges Example");
  console.log("=" .repeat(80));

  const graph = createRouterGraph();

  const queries = [
    "How do I implement a binary search tree in Python?",
    "What is the capital of Japan?",
    "Write a short poem about autumn",
    "Calculate the compound interest on $5000 at 5% for 3 years",
    "Hello! How are you today?",
    "Explain the difference between REST and GraphQL APIs"
  ];

  for (const query of queries) {
    console.log("\n" + "=" .repeat(80));
    console.log(`📝 Query: ${query}`);
    console.log("=" .repeat(80));

    const initialState = {
      query: query,
      classification: "",
      response: "",
      confidence: 0,
      routingPath: []
    };

    const result = await graph.invoke(initialState);

    console.log("\n" + "=" .repeat(80));
    console.log("📊 ROUTING PATH:", result.routingPath.join(" → "));
    console.log("=" .repeat(80));
    console.log("💡 RESPONSE:");
    console.log("=" .repeat(80));
    console.log(result.response);
    console.log("\n");
  }

  // Demonstrate advanced router with subrouting
  console.log("\n" + "=" .repeat(80));
  console.log("🔄 ADVANCED ROUTER EXAMPLE (with sub-routing)");
  console.log("=" .repeat(80));

  const advancedGraph = createAdvancedRouterGraph();
  const technicalQuery = "My React app is crashing when I update state";

  const advancedResult = await advancedGraph.invoke({
    query: technicalQuery,
    classification: "",
    response: "",
    confidence: 0,
    routingPath: []
  });

  console.log("\n📊 Advanced Routing Path:", advancedResult.routingPath.join(" → "));
  console.log("Classification:", advancedResult.classification);
}

// Run if this is the main module
if (import.meta.url === `file:///${process.argv[1].replace(/\\/g, '/')}`)) {
  runExample().catch(console.error);
}

export { createRouterGraph, createAdvancedRouterGraph, ROUTER_PROMPT };
