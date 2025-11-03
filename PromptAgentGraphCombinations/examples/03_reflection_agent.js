/**
 * Example 3: ReflectionPrompt + ReflectionAgent + ReflectionGraph
 *
 * Purpose: Enables self-improvement and output validation through reflection
 * Use Case: Auto-correcting chatbots, summarizers, evaluators
 *
 * This implementation demonstrates:
 * - Self-critique and refinement loop
 * - Quality evaluation of generated content
 * - Iterative improvement based on reflection
 * - Stopping criteria based on quality threshold
 */

import { ChatOpenAI } from "@langchain/openai";
import { ChatPromptTemplate } from "@langchain/core/prompts";
import { StateGraph, END } from "@langchain/langgraph";
import dotenv from "dotenv";

dotenv.config();

// ============================================================================
// LAYER 1: PROMPTS - Generation and Reflection Prompts
// ============================================================================

const GENERATOR_PROMPT = `You are a helpful AI assistant tasked with generating high-quality content.

Task: {task}

Previous attempt (if any):
{previous_attempt}

Feedback from reflection (if any):
{reflection_feedback}

Generate your response. If this is a revision, improve based on the feedback provided.

Response:`;

const REFLECTOR_PROMPT = `You are a critical evaluator tasked with assessing the quality of AI-generated content.

Original task: {task}

Generated content:
{content}

Evaluate this content on the following criteria:
1. Accuracy - Is the information correct?
2. Completeness - Does it fully address the task?
3. Clarity - Is it clear and well-organized?
4. Coherence - Does it flow logically?
5. Conciseness - Is it appropriately detailed without unnecessary information?

Provide your evaluation in this format:

SCORES:
- Accuracy: [1-10]
- Completeness: [1-10]
- Clarity: [1-10]
- Coherence: [1-10]
- Conciseness: [1-10]

OVERALL SCORE: [average score]

FEEDBACK:
[Specific suggestions for improvement. If score is 8 or above, write "APPROVED"]

Be constructive and specific in your feedback.`;

const FINAL_REVISION_PROMPT = `You are tasked with creating a final polished version of the content.

Original task: {task}

Current content:
{content}

All feedback received:
{all_feedback}

Create the final, polished version incorporating all feedback. This is the last revision.

Final response:`;

// ============================================================================
// LAYER 2: STATE - Reflection State
// ============================================================================

class ReflectionState {
  task = "";
  content = "";
  reflections = [];
  scores = [];
  iteration = 0;
  maxIterations = 3;
  isApproved = false;
  finalContent = "";
}

// ============================================================================
// LAYER 3: AGENT NODES - Generator, Reflector, Reviser
// ============================================================================

async function generatorNode(state) {
  console.log(`\n✍️ GENERATOR NODE - Iteration ${state.iteration + 1}`);

  const llm = new ChatOpenAI({
    modelName: "gpt-4o-mini",
    temperature: 0.7
  });

  const prompt = ChatPromptTemplate.fromTemplate(GENERATOR_PROMPT);
  const chain = prompt.pipe(llm);

  const previousAttempt = state.content || "None";
  const reflectionFeedback = state.reflections.length > 0
    ? state.reflections[state.reflections.length - 1]
    : "None";

  const response = await chain.invoke({
    task: state.task,
    previous_attempt: previousAttempt,
    reflection_feedback: reflectionFeedback
  });

  const content = response.content;
  console.log(`📝 Generated content (${content.length} chars)`);

  return {
    ...state,
    content: content,
    iteration: state.iteration + 1
  };
}

async function reflectorNode(state) {
  console.log("\n🔍 REFLECTOR NODE - Evaluating content");

  const llm = new ChatOpenAI({
    modelName: "gpt-4o-mini",
    temperature: 0.3
  });

  const prompt = ChatPromptTemplate.fromTemplate(REFLECTOR_PROMPT);
  const chain = prompt.pipe(llm);

  const response = await chain.invoke({
    task: state.task,
    content: state.content
  });

  const evaluation = response.content;

  // Parse scores
  const scoreMatch = evaluation.match(/OVERALL SCORE:\s*([\d.]+)/);
  const overallScore = scoreMatch ? parseFloat(scoreMatch[1]) : 0;

  // Check if approved
  const isApproved = evaluation.includes("APPROVED") || overallScore >= 8;

  console.log(`📊 Overall Score: ${overallScore}/10`);
  console.log(`${isApproved ? "✅ APPROVED" : "⚠️ Needs improvement"}`);

  // Extract feedback
  const feedbackMatch = evaluation.match(/FEEDBACK:\s*([\s\S]*)/);
  const feedback = feedbackMatch ? feedbackMatch[1].trim() : evaluation;

  return {
    ...state,
    reflections: [...state.reflections, feedback],
    scores: [...state.scores, overallScore],
    isApproved: isApproved
  };
}

async function finalRevisionNode(state) {
  console.log("\n✨ FINAL REVISION NODE");

  const llm = new ChatOpenAI({
    modelName: "gpt-4o-mini",
    temperature: 0.5
  });

  const prompt = ChatPromptTemplate.fromTemplate(FINAL_REVISION_PROMPT);
  const chain = prompt.pipe(llm);

  const allFeedback = state.reflections.join("\n\n");

  const response = await chain.invoke({
    task: state.task,
    content: state.content,
    all_feedback: allFeedback
  });

  console.log("✅ Final revision complete");

  return {
    ...state,
    finalContent: response.content,
    isApproved: true
  };
}

// ============================================================================
// LAYER 4: GRAPH - Reflection Graph
// ============================================================================

function shouldContinue(state) {
  // If approved, we're done
  if (state.isApproved) {
    console.log("🎉 Content approved!");
    return "end";
  }

  // If max iterations reached, do final revision
  if (state.iteration >= state.maxIterations) {
    console.log("⏰ Max iterations reached, creating final revision");
    return "final_revision";
  }

  // Continue reflection loop
  return "reflect";
}

function shouldRevise(state) {
  // If approved, end
  if (state.isApproved) {
    return "end";
  }

  // Otherwise, generate new version
  return "generate";
}

function createReflectionGraph() {
  const workflow = new StateGraph({
    channels: {
      task: null,
      content: null,
      reflections: null,
      scores: null,
      iteration: null,
      maxIterations: null,
      isApproved: null,
      finalContent: null
    }
  });

  // Add nodes
  workflow.addNode("generator", generatorNode);
  workflow.addNode("reflector", reflectorNode);
  workflow.addNode("final_revision", finalRevisionNode);

  // Set entry point
  workflow.setEntryPoint("generator");

  // Add edges
  workflow.addConditionalEdges(
    "generator",
    shouldContinue,
    {
      reflect: "reflector",
      final_revision: "final_revision",
      end: END
    }
  );

  workflow.addConditionalEdges(
    "reflector",
    shouldRevise,
    {
      generate: "generator",
      end: END
    }
  );

  workflow.addEdge("final_revision", END);

  return workflow.compile();
}

// ============================================================================
// EXAMPLE USAGE
// ============================================================================

async function runExample() {
  console.log("=" .repeat(80));
  console.log("🚀 Reflection Agent Example");
  console.log("=" .repeat(80));

  const graph = createReflectionGraph();

  const tasks = [
    "Write a concise explanation of how neural networks learn, suitable for a beginner",
    "Create a professional email declining a job offer while maintaining a positive relationship",
    "Summarize the key benefits of using TypeScript over JavaScript in 3-4 bullet points"
  ];

  for (const task of tasks) {
    console.log("\n" + "=" .repeat(80));
    console.log(`📋 Task: ${task}`);
    console.log("=" .repeat(80));

    const initialState = {
      task: task,
      content: "",
      reflections: [],
      scores: [],
      iteration: 0,
      maxIterations: 3,
      isApproved: false,
      finalContent: ""
    };

    const result = await graph.invoke(initialState);

    console.log("\n" + "=" .repeat(80));
    console.log("📊 REFLECTION SUMMARY:");
    console.log("=" .repeat(80));
    console.log(`Iterations: ${result.iteration}`);
    console.log(`Scores: ${result.scores.join(" → ")}`);
    console.log("\n" + "=" .repeat(80));
    console.log("✅ FINAL CONTENT:");
    console.log("=" .repeat(80));
    console.log(result.finalContent || result.content);
    console.log("\n");
  }
}

// Run if this is the main module
if (import.meta.url === `file:///${process.argv[1].replace(/\\/g, '/')}`)) {
  runExample().catch(console.error);
}

export { createReflectionGraph, GENERATOR_PROMPT, REFLECTOR_PROMPT };
