"""
ReadOnlySharedMemory - Read-only wrapper for shared memory
Allows multiple chains to read from shared memory without modification
"""

from langchain.memory import ReadOnlySharedMemory, ConversationBufferMemory
from langchain.chains import ConversationChain, LLMChain
from langchain_openai import ChatOpenAI
from langchain.prompts import PromptTemplate
import os
from dotenv import load_dotenv

load_dotenv()

def demo_readonly_shared_memory():
    """
    ReadOnlySharedMemory provides read-only access to shared memory.
    Best for: Multiple agents/chains reading same context, preventing memory corruption
    Limitations: Cannot write to memory, needs underlying writable memory
    """

    llm = ChatOpenAI(temperature=0.7, model="gpt-3.5-turbo")

    print("=" * 60)
    print("BASIC READ-ONLY SHARED MEMORY")
    print("=" * 60)

    # Create a base writable memory
    base_memory = ConversationBufferMemory()

    # Add some initial context
    print("📝 Setting up base memory with conversation history...")
    base_memory.save_context(
        {"input": "My name is Alice and I'm a data scientist."},
        {"output": "Nice to meet you, Alice! Data science is fascinating."}
    )
    base_memory.save_context(
        {"input": "I specialize in machine learning and Python."},
        {"output": "Python is perfect for ML work!"}
    )
    base_memory.save_context(
        {"input": "I'm currently working on a recommendation system project."},
        {"output": "Recommendation systems are very valuable for e-commerce!"}
    )

    print("✓ Base memory populated")

    # Create read-only wrapper
    readonly_memory = ReadOnlySharedMemory(memory=base_memory)

    print("\n✓ Created read-only wrapper")
    print("✓ Multiple chains can now read this memory safely")

    # Show that we can read from readonly memory
    print("\n" + "=" * 60)
    print("READING FROM READ-ONLY MEMORY")
    print("=" * 60)

    memory_content = readonly_memory.load_memory_variables({})
    print("\n📖 Read-Only Memory Content:")
    print(memory_content["history"])

    print("\n" + "=" * 60)
    print("MULTIPLE CHAINS SHARING MEMORY")
    print("=" * 60)

    # Chain 1: General conversation
    chain1_memory = ReadOnlySharedMemory(memory=base_memory)
    chain1 = ConversationChain(
        llm=llm,
        memory=chain1_memory,
        verbose=False
    )

    # Chain 2: Technical advisor
    chain2_prompt = PromptTemplate(
        input_variables=["history", "input"],
        template="""You are a technical advisor. Use the conversation history to provide technical advice.

Conversation History:
{history}

Current Question: {input}

Technical Advice:"""
    )

    chain2_memory = ReadOnlySharedMemory(memory=base_memory)
    chain2 = ConversationChain(
        llm=llm,
        memory=chain2_memory,
        prompt=chain2_prompt,
        verbose=False
    )

    # Chain 3: Career coach
    chain3_prompt = PromptTemplate(
        input_variables=["history", "input"],
        template="""You are a career coach. Use the conversation history to provide career guidance.

Conversation History:
{history}

Current Question: {input}

Career Guidance:"""
    )

    chain3_memory = ReadOnlySharedMemory(memory=base_memory)
    chain3 = ConversationChain(
        llm=llm,
        memory=chain3_memory,
        prompt=chain3_prompt,
        verbose=False
    )

    print("✓ Created 3 chains, all reading from same base memory")
    print("  - Chain 1: General Conversation")
    print("  - Chain 2: Technical Advisor")
    print("  - Chain 3: Career Coach")

    # Query all chains with same information
    query = "What skills should I focus on?"

    print(f"\n🔍 Query to all chains: '{query}'")
    print("\n" + "=" * 60)

    response1 = chain1.predict(input=query)
    print("\n💬 Chain 1 (General):")
    print(response1)

    response2 = chain2.predict(input=query)
    print("\n🔧 Chain 2 (Technical Advisor):")
    print(response2)

    response3 = chain3.predict(input=query)
    print("\n📊 Chain 3 (Career Coach):")
    print(response3)

    print("\n" + "=" * 60)
    print("DEMONSTRATING READ-ONLY PROTECTION")
    print("=" * 60)

    print("\n📝 Adding new context to BASE memory...")
    base_memory.save_context(
        {"input": "I have 5 years of experience."},
        {"output": "That's significant experience in the field!"}
    )

    print("✓ Context added to base memory")

    # All readonly memories now see the new context
    print("\n📖 Read-only memories now include updated context:")
    print(readonly_memory.load_memory_variables({})["history"][-100:] + "...")

    print("\n⚠️  Note: Read-only memories cannot directly add context")
    print("   They only reflect changes made to the base memory")

    print("\n" + "=" * 60)
    print("USE CASE: MULTI-AGENT SYSTEM")
    print("=" * 60)

    # Simulate a multi-agent system with shared context
    shared_base = ConversationBufferMemory()

    # Add system context
    shared_base.save_context(
        {"input": "System: User John submitted a bug report for feature X."},
        {"output": "Acknowledged. Bug report logged."}
    )
    shared_base.save_context(
        {"input": "System: Bug affects 15% of users."},
        {"output": "High priority issue noted."}
    )

    # Create specialized agents
    # Agent 1: Bug Analyzer
    analyzer_prompt = PromptTemplate(
        input_variables=["history", "input"],
        template="""You are a Bug Analyzer agent.

Context:
{history}

Task: {input}

Analysis:"""
    )

    analyzer_memory = ReadOnlySharedMemory(memory=shared_base)
    analyzer_agent = LLMChain(
        llm=llm,
        memory=analyzer_memory,
        prompt=analyzer_prompt
    )

    # Agent 2: Priority Assessor
    priority_prompt = PromptTemplate(
        input_variables=["history", "input"],
        template="""You are a Priority Assessor agent.

Context:
{history}

Task: {input}

Assessment:"""
    )

    priority_memory = ReadOnlySharedMemory(memory=shared_base)
    priority_agent = LLMChain(
        llm=llm,
        memory=priority_memory,
        prompt=priority_prompt
    )

    print("✓ Multi-agent system created")
    print("  - Both agents share the same bug report context")
    print("  - Each agent has specialized role")

    print("\n🔍 Bug Analyzer Response:")
    analyzer_response = analyzer_agent.predict(
        input="Analyze the root cause of this bug",
        history=analyzer_memory.load_memory_variables({})["history"]
    )
    print(analyzer_response)

    print("\n📊 Priority Assessor Response:")
    priority_response = priority_agent.predict(
        input="What priority should this bug have?",
        history=priority_memory.load_memory_variables({})["history"]
    )
    print(priority_response)

    print("\n" + "=" * 60)
    print("READ-ONLY SHARED MEMORY BENEFITS")
    print("=" * 60)
    print("✓ Multiple chains/agents can safely read same memory")
    print("✓ Prevents accidental memory corruption")
    print("✓ Enables consistent context across agents")
    print("✓ Useful for orchestration patterns")
    print("✓ Supports specialized agent roles")

    print("\n" + "=" * 60)
    print("MEMORY STATES")
    print("=" * 60)
    print(f"Base memory messages: {len(base_memory.chat_memory.messages)}")
    print(f"Readonly memory messages: {len(readonly_memory.memory.chat_memory.messages)}")
    print("✓ Both reference the same underlying storage")

if __name__ == "__main__":
    print("\n" + "🔒 ReadOnlySharedMemory Demo 🔒".center(60))
    print("=" * 60)
    demo_readonly_shared_memory()
    print("\n✅ Demo completed successfully!")
