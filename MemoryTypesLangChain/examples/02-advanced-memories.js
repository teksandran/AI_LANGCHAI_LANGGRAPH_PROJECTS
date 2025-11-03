/**
 * Advanced Memory Types in LangChain
 *
 * This file demonstrates advanced memory implementations:
 * 1. ConversationKGMemory (Knowledge Graph Memory)
 * 2. VectorStoreRetrieverMemory
 * 3. CombinedMemory
 * 4. EntityMemory
 */

import { config } from 'dotenv';
import { ChatOpenAI } from '@langchain/openai';
import { OpenAIEmbeddings } from '@langchain/openai';
import { ConversationChain } from 'langchain/chains';
import { MemoryVectorStore } from 'langchain/vectorstores/memory';
import { VectorStoreRetrieverMemory } from 'langchain/memory';
import { CombinedMemory, BufferMemory } from 'langchain/memory';
import { EntityMemory } from 'langchain/memory';
import { ENTITY_MEMORY_CONVERSATION_TEMPLATE } from 'langchain/memory';
import { PromptTemplate } from '@langchain/core/prompts';

config();

// Initialize LLM and Embeddings
const llm = new ChatOpenAI({
  temperature: 0.7,
  modelName: 'gpt-3.5-turbo',
  openAIApiKey: process.env.OPENAI_API_KEY,
});

const embeddings = new OpenAIEmbeddings({
  openAIApiKey: process.env.OPENAI_API_KEY,
});

/**
 * 1. ConversationKGMemory (Knowledge Graph Memory)
 * Extracts entities and their relationships to build a knowledge graph
 * Best for: Complex conversations with multiple entities and relationships
 */
async function demonstrateKGMemory() {
  console.log('\n========== 1. ConversationKGMemory ==========');
  console.log('Description: Builds a knowledge graph from conversation\n');

  // Note: ConversationKGMemory is deprecated in newer versions
  // This is a conceptual implementation
  console.log('⚠️  ConversationKGMemory is deprecated in LangChain v0.2+');
  console.log('Conceptual example of how it worked:\n');

  const mockKGMemory = {
    kg: {},
    async addToKG(input, output) {
      // Extract entities and relationships (simplified)
      const entities = this.extractEntities(input + ' ' + output);
      entities.forEach(entity => {
        if (!this.kg[entity.subject]) {
          this.kg[entity.subject] = {};
        }
        this.kg[entity.subject][entity.predicate] = entity.object;
      });
    },
    extractEntities(text) {
      // Simplified entity extraction
      const entities = [];
      if (text.includes('Alice works at Google')) {
        entities.push({ subject: 'Alice', predicate: 'works_at', object: 'Google' });
      }
      if (text.includes('lives in Seattle')) {
        entities.push({ subject: 'Alice', predicate: 'lives_in', object: 'Seattle' });
      }
      return entities;
    },
    getKG() {
      return this.kg;
    }
  };

  // Simulate conversation
  await mockKGMemory.addToKG(
    'Alice works at Google and lives in Seattle',
    'Nice to meet you Alice!'
  );

  console.log('Knowledge Graph after conversation:');
  console.log(JSON.stringify(mockKGMemory.getKG(), null, 2));
  console.log('\nUse case: Track relationships between entities over long conversations');
}

/**
 * 2. VectorStoreRetrieverMemory
 * Stores memories in a vector database and retrieves most relevant ones
 * Best for: Large conversation histories where semantic search is needed
 */
async function demonstrateVectorStoreMemory() {
  console.log('\n\n========== 2. VectorStoreRetrieverMemory ==========');
  console.log('Description: Uses vector similarity to retrieve relevant memories\n');

  // Create a vector store
  const vectorStore = new MemoryVectorStore(embeddings);

  // Create memory with vector store retriever
  const memory = new VectorStoreRetrieverMemory({
    vectorStoreRetriever: vectorStore.asRetriever(3), // Retrieve top 3 relevant memories
    memoryKey: 'history',
    inputKey: 'input',
    returnDocs: true,
  });

  // Add some memories
  await memory.saveContext(
    { input: 'My favorite programming language is Python' },
    { output: 'That\'s great! Python is very versatile.' }
  );

  await memory.saveContext(
    { input: 'I love working with machine learning models' },
    { output: 'Machine learning is an exciting field!' }
  );

  await memory.saveContext(
    { input: 'I enjoy hiking in the mountains' },
    { output: 'Hiking is a wonderful outdoor activity!' }
  );

  await memory.saveContext(
    { input: 'My cat is named Whiskers' },
    { output: 'Whiskers is a cute name for a cat!' }
  );

  // Query for relevant memories
  console.log('Query: "Tell me about my programming interests"');
  const relevantMemories = await memory.loadMemoryVariables({
    input: 'Tell me about my programming interests',
  });
  console.log('\nRetrieved relevant memories:');
  console.log(JSON.stringify(relevantMemories, null, 2));

  console.log('\n\nQuery: "What pets do I have?"');
  const petMemories = await memory.loadMemoryVariables({
    input: 'What pets do I have?',
  });
  console.log('\nRetrieved relevant memories:');
  console.log(JSON.stringify(petMemories, null, 2));
}

/**
 * 3. CombinedMemory
 * Combines multiple memory types for sophisticated memory management
 * Best for: Applications needing both short-term and long-term memory
 */
async function demonstrateCombinedMemory() {
  console.log('\n\n========== 3. CombinedMemory ==========');
  console.log('Description: Combines multiple memory types (Buffer + Vector)\n');

  // Create short-term memory (buffer)
  const shortTermMemory = new BufferMemory({
    memoryKey: 'chat_history',
    inputKey: 'input',
    returnMessages: true,
  });

  // Create long-term memory (vector store)
  const vectorStore = new MemoryVectorStore(embeddings);
  const longTermMemory = new VectorStoreRetrieverMemory({
    vectorStoreRetriever: vectorStore.asRetriever(2),
    memoryKey: 'long_term_memory',
    inputKey: 'input',
    returnDocs: true,
  });

  // Combine memories
  const combinedMemory = new CombinedMemory({
    memories: [shortTermMemory, longTermMemory],
  });

  // Save context to both memories
  await combinedMemory.saveContext(
    { input: 'I graduated from MIT in 2020' },
    { output: 'Congratulations on your MIT degree!' }
  );

  await combinedMemory.saveContext(
    { input: 'I am currently working on AI research' },
    { output: 'AI research is a fascinating field!' }
  );

  // Load from combined memory
  const memories = await combinedMemory.loadMemoryVariables({
    input: 'What do you know about my education?',
  });

  console.log('Combined Memory Contents:');
  console.log(JSON.stringify(memories, null, 2));
  console.log('\nBenefit: Short-term keeps recent context, long-term retrieves relevant history');
}

/**
 * 4. EntityMemory
 * Tracks and remembers information about specific entities
 * Best for: Conversations involving multiple people, places, or things
 */
async function demonstrateEntityMemory() {
  console.log('\n\n========== 4. EntityMemory ==========');
  console.log('Description: Tracks information about specific entities\n');

  const memory = new EntityMemory({
    llm,
    chatHistoryKey: 'history',
    entitiesKey: 'entities',
    returnMessages: true,
  });

  // Custom template for entity extraction
  const template = `You are having a conversation with a human. Extract and update information about entities mentioned.

Current entities:
{entities}

Conversation:
{history}
Human: {input}
AI:`;

  const prompt = PromptTemplate.fromTemplate(template);

  const chain = new ConversationChain({
    llm,
    memory,
    prompt,
  });

  // Have conversations about different entities
  console.log('Conversation 1:');
  const response1 = await chain.call({
    input: 'My colleague Sarah is a data scientist at Tesla. She loves rock climbing.',
  });
  console.log('User: My colleague Sarah is a data scientist at Tesla...');
  console.log('AI:', response1.response);

  console.log('\n\nConversation 2:');
  const response2 = await chain.call({
    input: 'I also work with John, who is a software engineer and plays guitar.',
  });
  console.log('User: I also work with John, who is a software engineer...');
  console.log('AI:', response2.response);

  console.log('\n\nConversation 3:');
  const response3 = await chain.call({
    input: 'What do you remember about Sarah and John?',
  });
  console.log('User: What do you remember about Sarah and John?');
  console.log('AI:', response3.response);

  // Show entity memory
  const memoryVariables = await memory.loadMemoryVariables({ input: '' });
  console.log('\n--- Entity Memory ---');
  console.log(JSON.stringify(memoryVariables, null, 2));
}

/**
 * Main execution function
 */
async function main() {
  console.log('🧠 LangChain Advanced Memory Types Demonstration');
  console.log('================================================');

  try {
    await demonstrateKGMemory();
    await demonstrateVectorStoreMemory();
    await demonstrateCombinedMemory();
    await demonstrateEntityMemory();

    console.log('\n\n✅ All advanced memory demonstrations completed!');
  } catch (error) {
    console.error('❌ Error:', error.message);
    console.error('Stack:', error.stack);
    console.error('\nMake sure your OPENAI_API_KEY is set in .env file');
  }
}

// Run the demonstrations
main();
