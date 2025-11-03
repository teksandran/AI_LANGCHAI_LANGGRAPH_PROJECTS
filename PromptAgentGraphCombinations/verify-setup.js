#!/usr/bin/env node

/**
 * Setup Verification Script
 *
 * Run this script to verify your installation is correct:
 * node verify-setup.js
 */

import dotenv from "dotenv";
import { ChatOpenAI } from "@langchain/openai";

console.log("🔍 Verifying Project Setup...\n");

// Check 1: Environment Variables
console.log("1️⃣ Checking environment variables...");
dotenv.config();

if (!process.env.OPENAI_API_KEY) {
  console.log("   ❌ OPENAI_API_KEY not found");
  console.log("   → Copy .env.example to .env");
  console.log("   → Add your OpenAI API key to .env");
  process.exit(1);
} else {
  console.log("   ✅ OPENAI_API_KEY found");
}

// Check 2: Dependencies
console.log("\n2️⃣ Checking dependencies...");
try {
  await import("@langchain/core");
  console.log("   ✅ @langchain/core installed");
} catch (error) {
  console.log("   ❌ @langchain/core not found");
  console.log("   → Run: npm install");
  process.exit(1);
}

try {
  await import("langgraph");
  console.log("   ✅ langgraph installed");
} catch (error) {
  console.log("   ❌ langgraph not found");
  console.log("   → Run: npm install");
  process.exit(1);
}

// Check 3: API Connection
console.log("\n3️⃣ Testing OpenAI API connection...");
try {
  const llm = new ChatOpenAI({
    modelName: "gpt-4o-mini",
    temperature: 0
  });

  const response = await llm.invoke("Say 'Setup verified!' if you can read this.");
  console.log("   ✅ API connection successful");
  console.log(`   Response: "${response.content}"`);
} catch (error) {
  console.log("   ❌ API connection failed");
  console.log(`   Error: ${error.message}`);
  console.log("   → Check your API key in .env");
  process.exit(1);
}

// Check 4: Example Files
console.log("\n4️⃣ Checking example files...");
const examples = [
  "examples/01_react_tool_orchestration.js",
  "examples/02_plan_and_execute.js",
  "examples/03_reflection_agent.js",
  "examples/04_rag_retrieval.js",
  "examples/05_router_conditional.js",
  "examples/06_supervisor_multiagent.js",
  "examples/07_combined_react_reflection.js"
];

import { existsSync } from "fs";

let allExist = true;
for (const example of examples) {
  if (existsSync(example)) {
    console.log(`   ✅ ${example}`);
  } else {
    console.log(`   ❌ ${example} not found`);
    allExist = false;
  }
}

if (!allExist) {
  console.log("\n   → Some example files are missing");
  process.exit(1);
}

// Check 5: Documentation Files
console.log("\n5️⃣ Checking documentation files...");
const docs = [
  "README.md",
  "QUICKSTART.md",
  "PATTERNS.md",
  "ARCHITECTURE.md",
  "INDEX.md"
];

let allDocsExist = true;
for (const doc of docs) {
  if (existsSync(doc)) {
    console.log(`   ✅ ${doc}`);
  } else {
    console.log(`   ❌ ${doc} not found`);
    allDocsExist = false;
  }
}

if (!allDocsExist) {
  console.log("\n   → Some documentation files are missing");
  process.exit(1);
}

// Success!
console.log("\n" + "=".repeat(60));
console.log("✅ Setup verification complete!");
console.log("=".repeat(60));

console.log("\n📚 Next steps:");
console.log("   1. Read QUICKSTART.md for a 5-minute introduction");
console.log("   2. Run your first example: npm run react-example");
console.log("   3. Explore all 7 patterns");
console.log("   4. Read ARCHITECTURE.md for deep dive");

console.log("\n🚀 Available examples:");
console.log("   npm run react-example    - ReAct Agent (easiest, start here)");
console.log("   npm run plan-execute     - Plan & Execute Agent");
console.log("   npm run reflection       - Reflection Agent");
console.log("   npm run rag             - RAG (Retrieval-Augmented Generation)");
console.log("   npm run router          - Router Agent");
console.log("   npm run supervisor      - Supervisor Multi-Agent");
console.log("   npm run combined        - Combined Pattern (advanced)");

console.log("\n💡 Tip: Start with 'npm run react-example' to see a simple agent in action!\n");
