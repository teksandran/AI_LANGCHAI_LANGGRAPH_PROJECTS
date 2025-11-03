/**
 * Example 4: RAGPromptTemplate + RetrievalAgent + RAGGraph
 *
 * Purpose: Grounded retrieval-augmented generation for factual responses
 * Use Case: Document QA, internal knowledge bases, enterprise data
 *
 * This implementation demonstrates:
 * - Document ingestion and vectorization
 * - Semantic search and retrieval
 * - Context-grounded response generation
 * - Citation and source tracking
 */

import { ChatOpenAI, OpenAIEmbeddings } from "@langchain/openai";
import { ChatPromptTemplate } from "@langchain/core/prompts";
import { StateGraph, END } from "@langchain/langgraph";
import { MemoryVectorStore } from "langchain/vectorstores/memory";
import { RecursiveCharacterTextSplitter } from "@langchain/textsplitters";
import { Document } from "@langchain/core/documents";
import dotenv from "dotenv";

dotenv.config();

// ============================================================================
// LAYER 1: PROMPTS - RAG Prompt Templates
// ============================================================================

const RAG_SYSTEM_PROMPT = `You are a helpful AI assistant that answers questions based on provided context.

IMPORTANT RULES:
1. Only use information from the provided context to answer questions
2. If the context doesn't contain enough information, say so clearly
3. Cite the source document when providing information
4. Be specific and accurate - don't make up information
5. If multiple sources say different things, acknowledge the discrepancy`;

const RAG_QUERY_PROMPT = `Context from knowledge base:

{context}

---

Question: {question}

Answer the question based on the context above. Include source citations where appropriate.

Answer:`;

const RETRIEVAL_EVALUATOR_PROMPT = `Evaluate if the following retrieved documents contain sufficient information to answer the question.

Question: {question}

Retrieved Documents:
{documents}

Respond with:
- SUFFICIENT: if documents contain enough information
- INSUFFICIENT: if more retrieval is needed
- REFORMULATE: if the question should be rephrased for better retrieval

Provide brief reasoning for your decision.

Evaluation:`;

// ============================================================================
// LAYER 2: KNOWLEDGE BASE - Sample Documents
// ============================================================================

const SAMPLE_DOCUMENTS = [
  {
    content: `LangChain is a framework for developing applications powered by language models.
    It provides modular components for working with LLMs, including prompt templates, chains, and agents.
    LangChain supports multiple LLM providers like OpenAI, Anthropic, and others.
    The framework was created to make it easier to build LLM applications.`,
    metadata: { source: "langchain_overview.txt", category: "framework" }
  },
  {
    content: `LangGraph is a library for building stateful, multi-actor applications with LLMs.
    It extends LangChain with graph-based orchestration capabilities. LangGraph allows you to define
    complex workflows as graphs with nodes and edges. It's particularly useful for building agents
    that need to maintain state across multiple steps.`,
    metadata: { source: "langgraph_intro.txt", category: "framework" }
  },
  {
    content: `Retrieval-Augmented Generation (RAG) is a technique that combines information retrieval
    with text generation. RAG systems first retrieve relevant documents from a knowledge base,
    then use those documents as context for generating responses. This approach grounds LLM outputs
    in factual information and reduces hallucinations. RAG is commonly used for question-answering
    over proprietary data.`,
    metadata: { source: "rag_explanation.txt", category: "technique" }
  },
  {
    content: `Vector databases store embeddings - numerical representations of text. Popular vector
    databases include Pinecone, Weaviate, Chroma, and Qdrant. These databases enable semantic search,
    where queries return results based on meaning rather than exact keyword matches. Vector databases
    are essential for RAG systems and other AI applications requiring semantic similarity.`,
    metadata: { source: "vector_db_guide.txt", category: "infrastructure" }
  },
  {
    content: `Prompt engineering is the practice of designing effective prompts for language models.
    Good prompts are clear, specific, and provide necessary context. Common techniques include
    few-shot learning (providing examples), chain-of-thought prompting (asking the model to reason
    step by step), and role prompting (assigning a persona to the model). Prompt templates help
    standardize and reuse effective prompts.`,
    metadata: { source: "prompt_engineering.txt", category: "technique" }
  },
  {
    content: `OpenAI's GPT-4 is a large multimodal model that can process both text and images.
    Released in March 2023, GPT-4 shows significant improvements over GPT-3.5 in reasoning,
    factual accuracy, and following complex instructions. It has a context window of up to 128k tokens
    in some variants. GPT-4 is available through OpenAI's API and ChatGPT Plus.`,
    metadata: { source: "gpt4_info.txt", category: "model" }
  }
];

// ============================================================================
// LAYER 3: STATE - RAG State
// ============================================================================

class RAGState {
  question = "";
  retrievedDocuments = [];
  context = "";
  answer = "";
  sources = [];
  retrievalAttempts = 0;
  maxRetrievalAttempts = 2;
  needsMoreRetrieval = false;
}

// ============================================================================
// LAYER 4: VECTOR STORE SETUP
// ============================================================================

async function createVectorStore() {
  console.log("📚 Initializing vector store with knowledge base...");

  const embeddings = new OpenAIEmbeddings({
    modelName: "text-embedding-3-small"
  });

  const documents = SAMPLE_DOCUMENTS.map(
    doc => new Document({
      pageContent: doc.content,
      metadata: doc.metadata
    })
  );

  // Split documents into chunks
  const splitter = new RecursiveCharacterTextSplitter({
    chunkSize: 500,
    chunkOverlap: 50
  });

  const splitDocs = await splitter.splitDocuments(documents);

  console.log(`   📄 Loaded ${SAMPLE_DOCUMENTS.length} documents`);
  console.log(`   ✂️ Split into ${splitDocs.length} chunks`);

  const vectorStore = await MemoryVectorStore.fromDocuments(
    splitDocs,
    embeddings
  );

  console.log("   ✅ Vector store ready\n");

  return vectorStore;
}

// ============================================================================
// LAYER 5: AGENT NODES - Retrieval, Evaluation, Generation
// ============================================================================

async function retrievalNode(state, vectorStore) {
  console.log(`\n🔍 RETRIEVAL NODE - Attempt ${state.retrievalAttempts + 1}`);
  console.log(`   Query: "${state.question}"`);

  const k = 3; // Number of documents to retrieve
  const results = await vectorStore.similaritySearch(state.question, k);

  console.log(`   📄 Retrieved ${results.length} documents`);

  results.forEach((doc, i) => {
    console.log(`      ${i + 1}. ${doc.metadata.source} (${doc.metadata.category})`);
  });

  return {
    ...state,
    retrievedDocuments: results,
    retrievalAttempts: state.retrievalAttempts + 1
  };
}

async function evaluationNode(state) {
  console.log("\n📊 EVALUATION NODE - Checking retrieval quality");

  const llm = new ChatOpenAI({
    modelName: "gpt-4o-mini",
    temperature: 0
  });

  const docsText = state.retrievedDocuments
    .map((doc, i) => `Document ${i + 1} (${doc.metadata.source}):\n${doc.pageContent}`)
    .join("\n\n");

  const prompt = ChatPromptTemplate.fromTemplate(RETRIEVAL_EVALUATOR_PROMPT);
  const chain = prompt.pipe(llm);

  const response = await chain.invoke({
    question: state.question,
    documents: docsText
  });

  const evaluation = response.content;
  const needsMore = evaluation.includes("INSUFFICIENT") || evaluation.includes("REFORMULATE");

  console.log(`   ${needsMore ? "⚠️ Needs more retrieval" : "✅ Sufficient context"}`);

  return {
    ...state,
    needsMoreRetrieval: needsMore && state.retrievalAttempts < state.maxRetrievalAttempts
  };
}

async function generationNode(state) {
  console.log("\n✍️ GENERATION NODE - Creating answer");

  const llm = new ChatOpenAI({
    modelName: "gpt-4o-mini",
    temperature: 0.3
  });

  // Prepare context with source citations
  const context = state.retrievedDocuments
    .map((doc, i) => `[Source: ${doc.metadata.source}]\n${doc.pageContent}`)
    .join("\n\n---\n\n");

  const systemPrompt = ChatPromptTemplate.fromMessages([
    ["system", RAG_SYSTEM_PROMPT],
    ["human", RAG_QUERY_PROMPT]
  ]);

  const chain = systemPrompt.pipe(llm);

  const response = await chain.invoke({
    context: context,
    question: state.question
  });

  const sources = [...new Set(state.retrievedDocuments.map(doc => doc.metadata.source))];

  console.log(`   ✅ Generated answer with ${sources.length} sources`);

  return {
    ...state,
    context: context,
    answer: response.content,
    sources: sources
  };
}

// ============================================================================
// LAYER 6: GRAPH - RAG Graph
// ============================================================================

function shouldContinueRetrieval(state) {
  if (state.needsMoreRetrieval && state.retrievalAttempts < state.maxRetrievalAttempts) {
    return "retrieve";
  }
  return "generate";
}

function createRAGGraph(vectorStore) {
  const workflow = new StateGraph({
    channels: {
      question: null,
      retrievedDocuments: null,
      context: null,
      answer: null,
      sources: null,
      retrievalAttempts: null,
      maxRetrievalAttempts: null,
      needsMoreRetrieval: null
    }
  });

  // Add nodes with vectorStore binding
  workflow.addNode("retrieval", (state) => retrievalNode(state, vectorStore));
  workflow.addNode("evaluation", evaluationNode);
  workflow.addNode("generation", generationNode);

  // Set entry point
  workflow.setEntryPoint("retrieval");

  // Add edges
  workflow.addEdge("retrieval", "evaluation");

  workflow.addConditionalEdges(
    "evaluation",
    shouldContinueRetrieval,
    {
      retrieve: "retrieval",
      generate: "generation"
    }
  );

  workflow.addEdge("generation", END);

  return workflow.compile();
}

// ============================================================================
// EXAMPLE USAGE
// ============================================================================

async function runExample() {
  console.log("=" .repeat(80));
  console.log("🚀 RAG (Retrieval-Augmented Generation) Example");
  console.log("=" .repeat(80));

  // Initialize vector store
  const vectorStore = await createVectorStore();

  // Create graph
  const graph = createRAGGraph(vectorStore);

  const questions = [
    "What is LangGraph and how does it relate to LangChain?",
    "Explain how RAG systems work and why they're useful",
    "What are the advantages of GPT-4 over previous models?",
    "How do vector databases enable semantic search?"
  ];

  for (const question of questions) {
    console.log("\n" + "=" .repeat(80));
    console.log(`❓ Question: ${question}`);
    console.log("=" .repeat(80));

    const initialState = {
      question: question,
      retrievedDocuments: [],
      context: "",
      answer: "",
      sources: [],
      retrievalAttempts: 0,
      maxRetrievalAttempts: 2,
      needsMoreRetrieval: false
    };

    const result = await graph.invoke(initialState);

    console.log("\n" + "=" .repeat(80));
    console.log("💡 ANSWER:");
    console.log("=" .repeat(80));
    console.log(result.answer);
    console.log("\n📚 Sources:");
    result.sources.forEach(source => console.log(`   - ${source}`));
    console.log("\n");
  }
}

// Run if this is the main module
if (import.meta.url === `file:///${process.argv[1].replace(/\\/g, '/')}`)) {
  runExample().catch(console.error);
}

export { createRAGGraph, createVectorStore, RAG_QUERY_PROMPT, SAMPLE_DOCUMENTS };
