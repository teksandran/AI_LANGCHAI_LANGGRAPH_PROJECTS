/**
 * Conceptual Memory Types in LangChain
 *
 * This file demonstrates conceptual/advanced memory patterns:
 * 1. EphemeralMemory - Temporary, session-only memory
 * 2. SemanticMemory - Knowledge and facts memory
 * 3. EpisodicMemory - Event and experience memory
 * 4. ProceduralMemory - Skills and how-to memory
 *
 * These represent different cognitive memory systems inspired by human memory
 */

import { config } from 'dotenv';
import { ChatOpenAI } from '@langchain/openai';
import { OpenAIEmbeddings } from '@langchain/openai';
import { ConversationChain } from 'langchain/chains';
import { BufferMemory } from 'langchain/memory';
import { MemoryVectorStore } from 'langchain/vectorstores/memory';
import { VectorStoreRetrieverMemory } from 'langchain/memory';
import { ChatMessageHistory } from 'langchain/stores/message/in_memory';
import { HumanMessage, AIMessage, SystemMessage } from '@langchain/core/messages';
import { PromptTemplate } from '@langchain/core/prompts';

config();

const llm = new ChatOpenAI({
  temperature: 0.7,
  modelName: 'gpt-3.5-turbo',
  openAIApiKey: process.env.OPENAI_API_KEY,
});

const embeddings = new OpenAIEmbeddings({
  openAIApiKey: process.env.OPENAI_API_KEY,
});

/**
 * 1. EphemeralMemory
 * Temporary memory that exists only during the session
 * Automatically cleared when session ends or timeout occurs
 * Best for: Privacy-sensitive applications, temporary contexts
 */
async function demonstrateEphemeralMemory() {
  console.log('\n========== 1. EphemeralMemory ==========');
  console.log('Description: Temporary, session-only memory (auto-expires)\n');

  class EphemeralMemory extends BufferMemory {
    constructor(options = {}) {
      super(options);
      this.timeout = options.timeout || 300000; // 5 minutes default
      this.createdAt = Date.now();
      this.autoExpire = options.autoExpire !== false;
    }

    async loadMemoryVariables(values) {
      // Check if memory has expired
      if (this.autoExpire && Date.now() - this.createdAt > this.timeout) {
        console.log('⏰ Memory expired, clearing...');
        await this.clear();
        this.createdAt = Date.now();
      }
      return super.loadMemoryVariables(values);
    }

    getRemainingTime() {
      const elapsed = Date.now() - this.createdAt;
      const remaining = Math.max(0, this.timeout - elapsed);
      return Math.floor(remaining / 1000); // seconds
    }
  }

  // Create ephemeral memory with 30-second timeout
  const memory = new EphemeralMemory({
    timeout: 30000, // 30 seconds
    returnMessages: true,
    memoryKey: 'history',
  });

  const chain = new ConversationChain({ llm, memory });

  console.log('Creating temporary session (expires in 30 seconds)...\n');

  // First conversation
  const response1 = await chain.call({
    input: 'Remember this secret code: ALPHA-7-BRAVO',
  });
  console.log('User: Remember this secret code: ALPHA-7-BRAVO');
  console.log('AI:', response1.response);
  console.log(`⏱️  Time remaining: ${memory.getRemainingTime()}s`);

  // Immediate recall
  const response2 = await chain.call({
    input: 'What was the secret code?',
  });
  console.log('\nUser: What was the secret code?');
  console.log('AI:', response2.response);
  console.log(`⏱️  Time remaining: ${memory.getRemainingTime()}s`);

  // Simulate timeout
  console.log('\n⏳ Simulating 31 seconds passing...');
  memory.createdAt = Date.now() - 31000; // Simulate 31 seconds ago

  const response3 = await chain.call({
    input: 'What was the secret code again?',
  });
  console.log('\nUser: What was the secret code again?');
  console.log('AI:', response3.response);
  console.log('✅ Memory auto-expired and cleared for privacy');

  console.log('\n📊 Use Cases:');
  console.log('- Privacy-sensitive conversations');
  console.log('- Temporary support sessions');
  console.log('- One-time authentication contexts');
  console.log('- GDPR-compliant temporary data');
}

/**
 * 2. SemanticMemory
 * Stores factual knowledge and concepts
 * Organized by meaning and relationships
 * Best for: Knowledge bases, fact retention, Q&A systems
 */
async function demonstrateSemanticMemory() {
  console.log('\n\n========== 2. SemanticMemory ==========');
  console.log('Description: Stores facts and knowledge (like a knowledge base)\n');

  class SemanticMemory {
    constructor(embeddings) {
      this.vectorStore = new MemoryVectorStore(embeddings);
      this.facts = new Map();
    }

    async learn(topic, fact, metadata = {}) {
      // Store in vector store for semantic search
      await this.vectorStore.addDocuments([
        {
          pageContent: `${topic}: ${fact}`,
          metadata: { topic, timestamp: new Date().toISOString(), ...metadata },
        },
      ]);

      // Also store in structured format
      if (!this.facts.has(topic)) {
        this.facts.set(topic, []);
      }
      this.facts.get(topic).push(fact);

      console.log(`✅ Learned: [${topic}] ${fact}`);
    }

    async recall(query, k = 3) {
      // Semantic search for relevant facts
      const results = await this.vectorStore.similaritySearch(query, k);
      return results;
    }

    async getTopicFacts(topic) {
      return this.facts.get(topic) || [];
    }

    getAllTopics() {
      return Array.from(this.facts.keys());
    }
  }

  const semanticMemory = new SemanticMemory(embeddings);

  // Learn various facts
  console.log('Learning facts...\n');

  await semanticMemory.learn(
    'JavaScript',
    'JavaScript is a high-level, interpreted programming language.',
    { category: 'programming' }
  );

  await semanticMemory.learn(
    'JavaScript',
    'JavaScript supports event-driven, functional, and imperative programming.',
    { category: 'programming' }
  );

  await semanticMemory.learn(
    'Python',
    'Python emphasizes code readability with significant whitespace.',
    { category: 'programming' }
  );

  await semanticMemory.learn(
    'Machine Learning',
    'Machine learning is a subset of AI focused on learning from data.',
    { category: 'ai' }
  );

  await semanticMemory.learn(
    'Neural Networks',
    'Neural networks are computing systems inspired by biological neural networks.',
    { category: 'ai' }
  );

  // Recall facts semantically
  console.log('\n--- Semantic Recall ---\n');

  console.log('Query: "Tell me about programming languages"');
  const programmingFacts = await semanticMemory.recall('programming languages', 2);
  programmingFacts.forEach((doc, i) => {
    console.log(`${i + 1}. ${doc.pageContent}`);
  });

  console.log('\nQuery: "What is AI and learning?"');
  const aiFacts = await semanticMemory.recall('AI and learning', 2);
  aiFacts.forEach((doc, i) => {
    console.log(`${i + 1}. ${doc.pageContent}`);
  });

  console.log('\n--- Structured Knowledge ---');
  console.log('Topics learned:', semanticMemory.getAllTopics());
  console.log('JavaScript facts:', await semanticMemory.getTopicFacts('JavaScript'));

  console.log('\n📊 Use Cases:');
  console.log('- FAQ and knowledge bases');
  console.log('- Educational tutoring systems');
  console.log('- Document Q&A systems');
  console.log('- Expert systems');
}

/**
 * 3. EpisodicMemory
 * Stores specific events and experiences with temporal context
 * Remembers when and where things happened
 * Best for: Conversation history, user journey tracking, audit logs
 */
async function demonstrateEpisodicMemory() {
  console.log('\n\n========== 3. EpisodicMemory ==========');
  console.log('Description: Stores events and experiences with context\n');

  class EpisodicMemory {
    constructor() {
      this.episodes = [];
      this.sessionStart = new Date();
    }

    async recordEpisode(event, context = {}) {
      const episode = {
        id: this.episodes.length + 1,
        event,
        timestamp: new Date(),
        relativeTime: Date.now() - this.sessionStart.getTime(),
        context: {
          location: context.location || 'unknown',
          mood: context.mood || 'neutral',
          participants: context.participants || [],
          ...context,
        },
      };

      this.episodes.push(episode);
      console.log(`📝 Recorded episode #${episode.id}: ${event}`);
      return episode;
    }

    async recallRecent(count = 5) {
      return this.episodes.slice(-count);
    }

    async recallByTimeRange(startTime, endTime) {
      return this.episodes.filter(ep => {
        const epTime = ep.timestamp.getTime();
        return epTime >= startTime.getTime() && epTime <= endTime.getTime();
      });
    }

    async recallByContext(contextKey, contextValue) {
      return this.episodes.filter(ep => ep.context[contextKey] === contextValue);
    }

    async summarize() {
      const duration = Date.now() - this.sessionStart.getTime();
      const minutes = Math.floor(duration / 60000);

      return {
        totalEpisodes: this.episodes.length,
        sessionDuration: `${minutes} minutes`,
        firstEpisode: this.episodes[0],
        lastEpisode: this.episodes[this.episodes.length - 1],
        locations: [...new Set(this.episodes.map(ep => ep.context.location))],
        moods: [...new Set(this.episodes.map(ep => ep.context.mood))],
      };
    }
  }

  const episodicMemory = new EpisodicMemory();

  // Record a series of events
  console.log('Recording events throughout a user session...\n');

  await episodicMemory.recordEpisode('User logged in', {
    location: 'homepage',
    mood: 'neutral',
  });

  await episodicMemory.recordEpisode('User asked about product pricing', {
    location: 'pricing-page',
    mood: 'curious',
    participants: ['user', 'chatbot'],
  });

  await episodicMemory.recordEpisode('User viewed premium plan details', {
    location: 'pricing-page',
    mood: 'interested',
  });

  await episodicMemory.recordEpisode('User requested a demo', {
    location: 'demo-request-form',
    mood: 'engaged',
    participants: ['user', 'chatbot', 'sales-bot'],
  });

  await episodicMemory.recordEpisode('User scheduled meeting', {
    location: 'calendar',
    mood: 'satisfied',
  });

  // Recall episodes
  console.log('\n--- Recent Episodes ---');
  const recent = await episodicMemory.recallRecent(3);
  recent.forEach(ep => {
    console.log(`${ep.id}. [${ep.context.location}] ${ep.event} (mood: ${ep.context.mood})`);
  });

  console.log('\n--- Episodes at Pricing Page ---');
  const pricingEvents = await episodicMemory.recallByContext('location', 'pricing-page');
  pricingEvents.forEach(ep => {
    console.log(`${ep.id}. ${ep.event} (mood: ${ep.context.mood})`);
  });

  console.log('\n--- Session Summary ---');
  const summary = await episodicMemory.summarize();
  console.log(JSON.stringify(summary, null, 2));

  console.log('\n📊 Use Cases:');
  console.log('- User journey tracking');
  console.log('- Conversation context awareness');
  console.log('- Personalized recommendations');
  console.log('- Debugging and audit logs');
  console.log('- Customer behavior analysis');
}

/**
 * 4. ProceduralMemory
 * Stores skills, procedures, and how-to knowledge
 * Remembers how to perform tasks
 * Best for: Task automation, workflow assistance, skill training
 */
async function demonstrateProceduralMemory() {
  console.log('\n\n========== 4. ProceduralMemory ==========');
  console.log('Description: Stores procedures and how-to knowledge\n');

  class ProceduralMemory {
    constructor() {
      this.procedures = new Map();
      this.executionHistory = [];
    }

    async learnProcedure(name, steps, metadata = {}) {
      this.procedures.set(name, {
        name,
        steps,
        metadata: {
          learnedAt: new Date(),
          timesExecuted: 0,
          successRate: 0,
          ...metadata,
        },
      });

      console.log(`✅ Learned procedure: ${name} (${steps.length} steps)`);
    }

    async executeProcedure(name, context = {}) {
      const procedure = this.procedures.get(name);
      if (!procedure) {
        throw new Error(`Procedure "${name}" not found`);
      }

      console.log(`\n🔄 Executing: ${name}`);
      const execution = {
        procedure: name,
        startTime: new Date(),
        steps: [],
        context,
      };

      for (let i = 0; i < procedure.steps.length; i++) {
        const step = procedure.steps[i];
        console.log(`  ${i + 1}. ${step.action}`);

        // Simulate step execution
        const stepResult = {
          step: i + 1,
          action: step.action,
          status: 'completed',
          timestamp: new Date(),
        };

        execution.steps.push(stepResult);

        // Optional: Add delay for realism
        await new Promise(resolve => setTimeout(resolve, 100));
      }

      execution.endTime = new Date();
      execution.duration = execution.endTime - execution.startTime;
      execution.status = 'success';

      this.executionHistory.push(execution);

      // Update procedure metadata
      procedure.metadata.timesExecuted++;
      procedure.metadata.lastExecuted = new Date();

      console.log(`✅ Completed in ${execution.duration}ms`);
      return execution;
    }

    async getProcedure(name) {
      return this.procedures.get(name);
    }

    async getAllProcedures() {
      return Array.from(this.procedures.entries()).map(([name, proc]) => ({
        name,
        stepCount: proc.steps.length,
        timesExecuted: proc.metadata.timesExecuted,
        lastExecuted: proc.metadata.lastExecuted,
      }));
    }

    async getExecutionHistory(procedureName = null) {
      if (procedureName) {
        return this.executionHistory.filter(ex => ex.procedure === procedureName);
      }
      return this.executionHistory;
    }
  }

  const proceduralMemory = new ProceduralMemory();

  // Learn procedures
  console.log('Learning procedures...\n');

  await proceduralMemory.learnProcedure('deploy_application', [
    { action: 'Run tests', command: 'npm test' },
    { action: 'Build application', command: 'npm run build' },
    { action: 'Create Docker image', command: 'docker build -t app:latest .' },
    { action: 'Push to registry', command: 'docker push app:latest' },
    { action: 'Deploy to production', command: 'kubectl apply -f deployment.yml' },
    { action: 'Verify deployment', command: 'kubectl rollout status deployment/app' },
  ], {
    category: 'devops',
    difficulty: 'intermediate',
  });

  await proceduralMemory.learnProcedure('troubleshoot_server', [
    { action: 'Check server status', command: 'systemctl status app' },
    { action: 'Check logs', command: 'tail -f /var/log/app.log' },
    { action: 'Check disk space', command: 'df -h' },
    { action: 'Check memory usage', command: 'free -h' },
    { action: 'Restart service if needed', command: 'systemctl restart app' },
  ], {
    category: 'troubleshooting',
    difficulty: 'beginner',
  });

  // Execute procedures
  await proceduralMemory.executeProcedure('deploy_application', {
    environment: 'production',
    version: 'v2.1.0',
  });

  await proceduralMemory.executeProcedure('troubleshoot_server', {
    server: 'prod-server-01',
    issue: 'high-cpu',
  });

  // Show learned procedures
  console.log('\n--- Learned Procedures ---');
  const allProcedures = await proceduralMemory.getAllProcedures();
  allProcedures.forEach(proc => {
    console.log(`- ${proc.name}: ${proc.stepCount} steps, executed ${proc.timesExecuted} times`);
  });

  // Show execution history
  console.log('\n--- Recent Executions ---');
  const history = await proceduralMemory.getExecutionHistory();
  history.forEach((exec, i) => {
    console.log(`${i + 1}. ${exec.procedure} - ${exec.status} (${exec.duration}ms)`);
  });

  console.log('\n📊 Use Cases:');
  console.log('- Automated task execution');
  console.log('- DevOps runbooks');
  console.log('- Customer support workflows');
  console.log('- Onboarding and training');
  console.log('- Quality assurance procedures');
}

/**
 * Integrated example: Combining all memory types
 */
async function demonstrateIntegratedMemory() {
  console.log('\n\n========== Integrated Memory System ==========');
  console.log('Description: Using all memory types together\n');

  console.log('🧠 Cognitive Architecture:');
  console.log('┌─────────────────────────────────────────────┐');
  console.log('│         INTEGRATED MEMORY SYSTEM            │');
  console.log('├─────────────────────────────────────────────┤');
  console.log('│                                             │');
  console.log('│  Ephemeral Memory    → Working memory       │');
  console.log('│  Semantic Memory     → Knowledge base       │');
  console.log('│  Episodic Memory     → Experience log       │');
  console.log('│  Procedural Memory   → Skill library        │');
  console.log('│                                             │');
  console.log('└─────────────────────────────────────────────┘');

  console.log('\nExample: Customer Support Bot');
  console.log('━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━');

  console.log('\n1. Ephemeral: Stores current conversation context (expires after session)');
  console.log('   "Customer mentioned issue with order #12345"');

  console.log('\n2. Semantic: Knows product facts and policies');
  console.log('   "Our return policy is 30 days with original receipt"');

  console.log('\n3. Episodic: Remembers customer history');
  console.log('   "Customer previously contacted about shipping on June 15th"');

  console.log('\n4. Procedural: Knows how to process returns');
  console.log('   "Step 1: Verify order, Step 2: Create return label, Step 3: Process refund"');

  console.log('\n✅ Result: Comprehensive, context-aware assistance');
  console.log('   The bot can provide informed help using multiple memory systems');
}

/**
 * Main execution function
 */
async function main() {
  console.log('🧠 LangChain Conceptual Memory Types');
  console.log('====================================');
  console.log('Inspired by human cognitive memory systems\n');

  try {
    await demonstrateEphemeralMemory();
    await demonstrateSemanticMemory();
    await demonstrateEpisodicMemory();
    await demonstrateProceduralMemory();
    await demonstrateIntegratedMemory();

    console.log('\n\n✅ All conceptual memory demonstrations completed!');
    console.log('\n💡 These memory types can be combined to create sophisticated AI systems');
    console.log('   that remember like humans: facts, experiences, skills, and context.');

  } catch (error) {
    console.error('❌ Error:', error.message);
    console.error('Stack:', error.stack);
  }
}

// Run the demonstrations
main();
