"""
CombinedMemory - Combines multiple memory types
Uses different memory strategies simultaneously
"""

from langchain.memory import (
    CombinedMemory,
    ConversationBufferMemory,
    ConversationSummaryMemory,
    ConversationEntityMemory,
    VectorStoreRetrieverMemory
)
from langchain.chains import ConversationChain
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langchain.vectorstores import FAISS
from langchain.prompts import PromptTemplate
import os
from dotenv import load_dotenv

load_dotenv()

def demo_combined_memory():
    """
    CombinedMemory allows using multiple memory types together.
    Best for: Complex applications, comprehensive context management
    Limitations: Increased complexity, higher API costs, more memory usage
    """

    llm = ChatOpenAI(temperature=0.7, model="gpt-3.5-turbo")

    print("=" * 60)
    print("BASIC COMBINED MEMORY: BUFFER + SUMMARY")
    print("=" * 60)

    # Combine buffer and summary memory
    conv_memory = ConversationBufferMemory(
        memory_key="chat_history",
        input_key="input"
    )

    summary_memory = ConversationSummaryMemory(
        llm=llm,
        memory_key="summary",
        input_key="input"
    )

    combined_memory = CombinedMemory(memories=[conv_memory, summary_memory])

    print("✓ Combined memory created with:")
    print("  - ConversationBufferMemory (full recent history)")
    print("  - ConversationSummaryMemory (progressive summary)")

    # Add some conversations
    conversations = [
        (
            "I'm building a web application using React and Node.js.",
            "That's a great tech stack! React for frontend and Node.js for backend is very popular."
        ),
        (
            "I'm implementing user authentication with JWT tokens.",
            "JWT is a good choice for stateless authentication. Make sure to handle token expiration properly."
        ),
        (
            "I also need to add payment processing with Stripe.",
            "Stripe has excellent documentation and SDKs. Don't forget PCI compliance considerations."
        ),
    ]

    for user_msg, ai_msg in conversations:
        combined_memory.save_context({"input": user_msg}, {"output": ai_msg})
        print(f"\n✓ Saved: {user_msg[:50]}...")

    print("\n" + "=" * 60)
    print("MEMORY CONTENTS")
    print("=" * 60)

    all_variables = combined_memory.load_memory_variables({})

    print("\n📝 Chat History (Buffer):")
    print(all_variables.get("chat_history", ""))

    print("\n📋 Summary:")
    print(all_variables.get("summary", ""))

    print("\n" + "=" * 60)
    print("ADVANCED: BUFFER + ENTITY + VECTOR STORE")
    print("=" * 60)

    # Create a more sophisticated combined memory
    # 1. Buffer for recent context
    buffer_mem = ConversationBufferMemory(
        memory_key="recent_chat",
        input_key="input",
        return_messages=False
    )

    # 2. Entity memory for tracking people/places/things
    entity_mem = ConversationEntityMemory(
        llm=llm,
        memory_key="entities",
        input_key="input"
    )

    # 3. Vector store for semantic search
    embeddings = OpenAIEmbeddings()
    vectorstore = FAISS.from_texts(
        ["initialization"],
        embedding=embeddings
    )
    vector_mem = VectorStoreRetrieverMemory(
        retriever=vectorstore.as_retriever(search_kwargs={"k": 2}),
        memory_key="relevant_history",
        input_key="input"
    )

    # Combine all three
    advanced_combined = CombinedMemory(
        memories=[buffer_mem, entity_mem, vector_mem]
    )

    print("✓ Advanced combined memory created with:")
    print("  - Buffer Memory (recent conversations)")
    print("  - Entity Memory (track entities)")
    print("  - Vector Store Memory (semantic search)")

    # Complex conversation with multiple aspects
    complex_convo = [
        (
            "Hi! I'm Dr. Sarah Chen, working at Stanford on AI research.",
            "Hello Dr. Chen! Stanford has a fantastic AI research program."
        ),
        (
            "I'm developing a new neural architecture for medical image analysis.",
            "Medical imaging is a crucial application of AI. What type of images are you analyzing?"
        ),
        (
            "Primarily MRI scans for brain tumor detection. We're using CNNs.",
            "CNNs are excellent for image analysis. Have you considered using transfer learning?"
        ),
        (
            "Yes! We're fine-tuning ResNet models on our medical dataset.",
            "ResNet is a solid choice. Make sure you have enough labeled medical data for fine-tuning."
        ),
    ]

    print("\n" + "=" * 60)
    print("BUILDING MULTI-FACETED CONTEXT")
    print("=" * 60)

    for user_msg, ai_msg in complex_convo:
        advanced_combined.save_context({"input": user_msg}, {"output": ai_msg})
        print(f"✓ Processed: {user_msg[:60]}...")

    # Query the combined memory
    print("\n" + "=" * 60)
    print("QUERYING COMBINED MEMORY")
    print("=" * 60)

    query_result = advanced_combined.load_memory_variables(
        {"input": "What do you know about the research?"}
    )

    print("\n🔍 Query: 'What do you know about the research?'")
    print("\n📝 Recent Chat:")
    print(query_result.get("recent_chat", "N/A")[:200] + "...")

    print("\n🏷️  Entities:")
    entities = query_result.get("entities", "N/A")
    print(str(entities)[:300] + "..." if len(str(entities)) > 300 else entities)

    print("\n🔍 Relevant History (Semantic Search):")
    print(query_result.get("relevant_history", "N/A")[:200] + "...")

    print("\n" + "=" * 60)
    print("CUSTOM PROMPT WITH COMBINED MEMORY")
    print("=" * 60)

    # Create custom prompt that uses all memory types
    custom_prompt = PromptTemplate(
        input_variables=["recent_chat", "entities", "relevant_history", "input"],
        template="""You are an AI assistant with multiple memory systems.

Recent Conversation:
{recent_chat}

Known Entities:
{entities}

Relevant Past Context:
{relevant_history}

Current Input: {input}

Response:"""
    )

    print("✓ Custom prompt template created")
    print("✓ Integrates: recent_chat, entities, relevant_history")

    print("\n" + "=" * 60)
    print("PRACTICAL USE CASE: CUSTOMER SUPPORT BOT")
    print("=" * 60)

    # Create combined memory for customer support
    support_buffer = ConversationBufferMemory(
        memory_key="conversation",
        input_key="input"
    )

    support_entity = ConversationEntityMemory(
        llm=llm,
        memory_key="customer_info",
        input_key="input"
    )

    support_combined = CombinedMemory(
        memories=[support_buffer, support_entity]
    )

    # Simulate customer support conversation
    support_convo = [
        (
            "Hi, my name is John Smith and I have an issue with order #12345.",
            "Hello John! I'll help you with order #12345. What seems to be the problem?"
        ),
        (
            "The product arrived damaged. I ordered it on June 15th.",
            "I'm sorry to hear that. Let me process a replacement for you right away."
        ),
        (
            "I'd prefer a refund instead. I paid $299 with my credit card.",
            "Understood. I'll process a $299 refund to your credit card."
        ),
    ]

    for user_msg, ai_msg in support_convo:
        support_combined.save_context({"input": user_msg}, {"output": ai_msg})

    support_context = support_combined.load_memory_variables({})

    print("\n📞 Customer Support Context:")
    print("\nFull Conversation:")
    print(support_context["conversation"])
    print("\nExtracted Customer Info:")
    print(support_context["customer_info"])

    print("\n" + "=" * 60)
    print("COMBINED MEMORY BENEFITS")
    print("=" * 60)
    print("✓ Maintains recent context (Buffer)")
    print("✓ Tracks important entities (Entity)")
    print("✓ Retrieves relevant past info (Vector Store)")
    print("✓ Summarizes long conversations (Summary)")
    print("✓ Provides comprehensive context for LLM")

if __name__ == "__main__":
    print("\n" + "🔗 CombinedMemory Demo 🔗".center(60))
    print("=" * 60)
    demo_combined_memory()
    print("\n✅ Demo completed successfully!")
