"""
Advanced Memory Types in LangChain (Python)

This file demonstrates advanced memory implementations:
1. ConversationKGMemory (Knowledge Graph Memory)
2. VectorStoreRetrieverMemory
3. CombinedMemory
4. EntityMemory
"""

import os
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langchain.chains import ConversationChain
from langchain.memory import (
    ConversationBufferMemory,
    VectorStoreRetrieverMemory,
    CombinedMemory,
    ConversationEntityMemory,
)
from langchain.vectorstores import FAISS
from langchain.prompts import PromptTemplate

# Load environment variables
load_dotenv()

# Initialize LLM and Embeddings
llm = ChatOpenAI(
    temperature=0.7,
    model_name="gpt-3.5-turbo",
    openai_api_key=os.getenv("OPENAI_API_KEY")
)

embeddings = OpenAIEmbeddings(openai_api_key=os.getenv("OPENAI_API_KEY"))


def demonstrate_kg_memory():
    """
    1. ConversationKGMemory (Knowledge Graph Memory)
    Extracts entities and their relationships to build a knowledge graph
    Best for: Complex conversations with multiple entities and relationships

    Note: ConversationKGMemory is deprecated in newer versions
    This shows the conceptual implementation
    """
    print("\n" + "=" * 50)
    print("1. ConversationKGMemory")
    print("=" * 50)
    print("Description: Builds a knowledge graph from conversation\n")

    print("⚠️  ConversationKGMemory is deprecated in LangChain v0.2+")
    print("Conceptual example of how it worked:\n")

    # Mock implementation to show concept
    knowledge_graph = {}

    # Simulate adding knowledge
    conversation_input = "Alice works at Google and lives in Seattle"

    # Simulated entity extraction
    entities = [
        {"subject": "Alice", "predicate": "works_at", "object": "Google"},
        {"subject": "Alice", "predicate": "lives_in", "object": "Seattle"}
    ]

    for entity in entities:
        subject = entity["subject"]
        if subject not in knowledge_graph:
            knowledge_graph[subject] = {}
        knowledge_graph[subject][entity["predicate"]] = entity["object"]

    print("Knowledge Graph after conversation:")
    for subject, relations in knowledge_graph.items():
        print(f"  {subject}:")
        for predicate, obj in relations.items():
            print(f"    - {predicate}: {obj}")

    print("\nUse case: Track relationships between entities over long conversations")


def demonstrate_vector_store_memory():
    """
    2. VectorStoreRetrieverMemory
    Stores memories in a vector database and retrieves most relevant ones
    Best for: Large conversation histories where semantic search is needed
    """
    print("\n\n" + "=" * 50)
    print("2. VectorStoreRetrieverMemory")
    print("=" * 50)
    print("Description: Uses vector similarity to retrieve relevant memories\n")

    # Create a FAISS vector store
    vectorstore = FAISS.from_texts(
        texts=["Initial text to create vectorstore"],
        embedding=embeddings
    )

    # Create retriever
    retriever = vectorstore.as_retriever(search_kwargs={"k": 3})

    # Create memory with vector store retriever
    memory = VectorStoreRetrieverMemory(
        retriever=retriever,
        memory_key="history",
        input_key="input",
    )

    # Add some memories
    print("Adding memories to vector store...\n")

    memory.save_context(
        {"input": "My favorite programming language is Python"},
        {"output": "That's great! Python is very versatile."}
    )

    memory.save_context(
        {"input": "I love working with machine learning models"},
        {"output": "Machine learning is an exciting field!"}
    )

    memory.save_context(
        {"input": "I enjoy hiking in the mountains"},
        {"output": "Hiking is a wonderful outdoor activity!"}
    )

    memory.save_context(
        {"input": "My cat is named Whiskers"},
        {"output": "Whiskers is a cute name for a cat!"}
    )

    # Query for relevant memories
    print("Query: 'Tell me about my programming interests'")
    relevant_memories = memory.load_memory_variables(
        {"input": "Tell me about my programming interests"}
    )
    print("\nRetrieved relevant memories:")
    print(relevant_memories["history"])

    print("\n\nQuery: 'What pets do I have?'")
    pet_memories = memory.load_memory_variables(
        {"input": "What pets do I have?"}
    )
    print("\nRetrieved relevant memories:")
    print(pet_memories["history"])


def demonstrate_combined_memory():
    """
    3. CombinedMemory
    Combines multiple memory types for sophisticated memory management
    Best for: Applications needing both short-term and long-term memory
    """
    print("\n\n" + "=" * 50)
    print("3. CombinedMemory")
    print("=" * 50)
    print("Description: Combines multiple memory types (Buffer + Vector)\n")

    # Create short-term memory (buffer)
    short_term_memory = ConversationBufferMemory(
        memory_key="chat_history",
        input_key="input",
        return_messages=True
    )

    # Create long-term memory (vector store)
    vectorstore = FAISS.from_texts(
        texts=["Initial text"],
        embedding=embeddings
    )
    retriever = vectorstore.as_retriever(search_kwargs={"k": 2})

    long_term_memory = VectorStoreRetrieverMemory(
        retriever=retriever,
        memory_key="long_term_memory",
        input_key="input",
    )

    # Combine memories
    combined_memory = CombinedMemory(
        memories=[short_term_memory, long_term_memory]
    )

    # Save context to both memories
    print("Saving contexts to combined memory...\n")

    combined_memory.save_context(
        {"input": "I graduated from MIT in 2020"},
        {"output": "Congratulations on your MIT degree!"}
    )

    combined_memory.save_context(
        {"input": "I am currently working on AI research"},
        {"output": "AI research is a fascinating field!"}
    )

    # Load from combined memory
    memories = combined_memory.load_memory_variables(
        {"input": "What do you know about my education?"}
    )

    print("Combined Memory Contents:")
    print(f"Chat History: {len(memories.get('chat_history', []))} messages")
    print(f"Long-term Memory: {memories.get('long_term_memory', 'N/A')}")
    print("\nBenefit: Short-term keeps recent context, long-term retrieves relevant history")


def demonstrate_entity_memory():
    """
    4. EntityMemory
    Tracks and remembers information about specific entities
    Best for: Conversations involving multiple people, places, or things
    """
    print("\n\n" + "=" * 50)
    print("4. ConversationEntityMemory")
    print("=" * 50)
    print("Description: Tracks information about specific entities\n")

    memory = ConversationEntityMemory(
        llm=llm,
        chat_history_key="history",
        k=5,  # Number of recent messages to keep
        return_messages=True
    )

    chain = ConversationChain(
        llm=llm,
        memory=memory,
        verbose=False
    )

    # Have conversations about different entities
    print("Conversation 1:")
    response1 = chain.predict(
        input="My colleague Sarah is a data scientist at Tesla. She loves rock climbing."
    )
    print("User: My colleague Sarah is a data scientist at Tesla...")
    print(f"AI: {response1}")

    print("\n\nConversation 2:")
    response2 = chain.predict(
        input="I also work with John, who is a software engineer and plays guitar."
    )
    print("User: I also work with John, who is a software engineer...")
    print(f"AI: {response2}")

    print("\n\nConversation 3:")
    response3 = chain.predict(
        input="What do you remember about Sarah and John?"
    )
    print("User: What do you remember about Sarah and John?")
    print(f"AI: {response3}")

    # Show entity memory
    print("\n--- Entity Memory ---")
    memory_vars = memory.load_memory_variables({"input": ""})
    if "entities" in memory_vars:
        print("Entities tracked:")
        for entity, info in memory_vars["entities"].items():
            print(f"  {entity}: {info}")


def main():
    """Main execution function"""
    print("🧠 LangChain Advanced Memory Types Demonstration (Python)")
    print("=" * 60)

    try:
        demonstrate_kg_memory()
        demonstrate_vector_store_memory()
        demonstrate_combined_memory()
        demonstrate_entity_memory()

        print("\n\n✅ All advanced memory demonstrations completed!")
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        print("\nMake sure your OPENAI_API_KEY is set in .env file")


if __name__ == "__main__":
    main()
