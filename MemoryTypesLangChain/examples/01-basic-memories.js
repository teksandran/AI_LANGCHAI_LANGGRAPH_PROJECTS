/**
 * Basic Memory Types in LangChain
 *
 * This file demonstrates the fundamental memory types:
 * 1. ConversationBufferMemory
 * 2. ConversationBufferWindowMemory
 * 3. ConversationSummaryMemory
 * 4. ConversationTokenBufferMemory
 */

import { config } from 'dotenv';
import { ChatOpenAI } from '@langchain/openai';
import { ConversationChain } from 'langchain/chains';
import {
  BufferMemory,
  BufferWindowMemory,
  ConversationSummaryMemory,
} from 'langchain/memory';
import { ConversationTokenBufferMemory } from 'langchain/memory';

config();

// Initialize LLM
const llm = new ChatOpenAI({
  temperature: 0.7,
  modelName: 'gpt-3.5-turbo',
  openAIApiKey: process.env.OPENAI_API_KEY,
});

/**
 * 1. ConversationBufferMemory
 * Stores entire conversation history without any modifications
 * Best for: Short conversations where full context is needed
 */
async function demonstrateBufferMemory() {
  console.log('\n========== 1. ConversationBufferMemory ==========');
  console.log('Description: Stores the entire conversation history\n');

  const memory = new BufferMemory({
    returnMessages: true,
    memoryKey: 'history',
  });

  const chain = new ConversationChain({
    llm,
    memory,
  });

  // Conversation 1
  const response1 = await chain.call({
    input: 'Hi! My name is Alice and I love programming.',
  });
  console.log('User: Hi! My name is Alice and I love programming.');
  console.log('AI:', response1.response);

  // Conversation 2
  const response2 = await chain.call({
    input: 'What is my name and what do I love?',
  });
  console.log('\nUser: What is my name and what do I love?');
  console.log('AI:', response2.response);

  // Show memory contents
  const memoryVariables = await memory.loadMemoryVariables({});
  console.log('\n--- Memory Contents ---');
  console.log(JSON.stringify(memoryVariables, null, 2));
}

/**
 * 2. ConversationBufferWindowMemory
 * Keeps only the last K interactions in memory
 * Best for: Long conversations where only recent context matters
 */
async function demonstrateBufferWindowMemory() {
  console.log('\n\n========== 2. ConversationBufferWindowMemory ==========');
  console.log('Description: Keeps only the last K interactions (window=2)\n');

  const memory = new BufferWindowMemory({
    k: 2, // Keep only last 2 interactions
    returnMessages: true,
    memoryKey: 'history',
  });

  const chain = new ConversationChain({
    llm,
    memory,
  });

  // Multiple conversations
  const conversations = [
    'My favorite color is blue.',
    'I work as a software engineer.',
    'I live in New York.',
    'What is my favorite color?', // Should not remember (outside window)
    'Where do I live?', // Should remember (inside window)
  ];

  for (const input of conversations) {
    const response = await chain.call({ input });
    console.log(`User: ${input}`);
    console.log(`AI: ${response.response}\n`);
  }

  // Show memory contents
  const memoryVariables = await memory.loadMemoryVariables({});
  console.log('--- Memory Contents (only last 2 interactions) ---');
  console.log(JSON.stringify(memoryVariables, null, 2));
}

/**
 * 3. ConversationSummaryMemory
 * Summarizes conversation over time to prevent token overflow
 * Best for: Very long conversations where context compression is needed
 */
async function demonstrateSummaryMemory() {
  console.log('\n\n========== 3. ConversationSummaryMemory ==========');
  console.log('Description: Summarizes the conversation to save tokens\n');

  const memory = new ConversationSummaryMemory({
    llm,
    returnMessages: true,
    memoryKey: 'history',
  });

  const chain = new ConversationChain({
    llm,
    memory,
  });

  // Long conversation
  const response1 = await chain.call({
    input: 'Hi! I am a data scientist working on machine learning projects. I specialize in natural language processing and computer vision.',
  });
  console.log('User: Hi! I am a data scientist working on machine learning projects...');
  console.log('AI:', response1.response);

  const response2 = await chain.call({
    input: 'I have worked with Python, TensorFlow, PyTorch, and scikit-learn for the past 5 years.',
  });
  console.log('\nUser: I have worked with Python, TensorFlow, PyTorch...');
  console.log('AI:', response2.response);

  const response3 = await chain.call({
    input: 'Can you summarize what you know about me?',
  });
  console.log('\nUser: Can you summarize what you know about me?');
  console.log('AI:', response3.response);

  // Show memory contents (will be summarized)
  const memoryVariables = await memory.loadMemoryVariables({});
  console.log('\n--- Memory Contents (Summarized) ---');
  console.log(JSON.stringify(memoryVariables, null, 2));
}

/**
 * 4. ConversationTokenBufferMemory
 * Keeps conversation history within a token limit
 * Best for: Managing token costs while maintaining recent context
 */
async function demonstrateTokenBufferMemory() {
  console.log('\n\n========== 4. ConversationTokenBufferMemory ==========');
  console.log('Description: Keeps messages within a token limit (max 100 tokens)\n');

  const memory = new ConversationTokenBufferMemory({
    llm,
    maxTokenLimit: 100,
    returnMessages: true,
    memoryKey: 'history',
  });

  const chain = new ConversationChain({
    llm,
    memory,
  });

  // Add multiple messages
  const conversations = [
    'I love hiking in the mountains during summer.',
    'My favorite programming language is Python.',
    'I enjoy reading science fiction novels.',
    'What hobbies have I mentioned?',
  ];

  for (const input of conversations) {
    const response = await chain.call({ input });
    console.log(`User: ${input}`);
    console.log(`AI: ${response.response}\n`);
  }

  // Show memory contents
  const memoryVariables = await memory.loadMemoryVariables({});
  console.log('--- Memory Contents (within token limit) ---');
  console.log(JSON.stringify(memoryVariables, null, 2));
}

/**
 * Main execution function
 */
async function main() {
  console.log('🧠 LangChain Basic Memory Types Demonstration');
  console.log('==============================================');

  try {
    await demonstrateBufferMemory();
    await demonstrateBufferWindowMemory();
    await demonstrateSummaryMemory();
    await demonstrateTokenBufferMemory();

    console.log('\n\n✅ All basic memory demonstrations completed!');
  } catch (error) {
    console.error('❌ Error:', error.message);
    console.error('Make sure your OPENAI_API_KEY is set in .env file');
  }
}

// Run the demonstrations
main();
