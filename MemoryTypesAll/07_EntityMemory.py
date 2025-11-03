"""
EntityMemory - Tracks and remembers entities (people, places, things)
Extracts and maintains knowledge about specific entities
"""

from langchain.memory import ConversationEntityMemory
from langchain.chains import ConversationChain
from langchain_openai import ChatOpenAI
import os
from dotenv import load_dotenv

load_dotenv()

def demo_entity_memory():
    """
    ConversationEntityMemory extracts and remembers facts about entities.
    Best for: Tracking people, places, organizations, personalization
    Limitations: Requires LLM for entity extraction, additional API costs
    """

    llm = ChatOpenAI(temperature=0, model="gpt-3.5-turbo")

    print("=" * 60)
    print("STANDALONE ENTITY MEMORY")
    print("=" * 60)

    memory = ConversationEntityMemory(llm=llm)

    # Conversation with multiple entities
    conversation_data = [
        (
            "Alice is a software engineer at Google. She works on machine learning projects.",
            "That's interesting! Google has many exciting ML projects."
        ),
        (
            "She lives in San Francisco and loves hiking in her free time.",
            "San Francisco has great hiking trails nearby in the Bay Area."
        ),
        (
            "Her colleague Bob is a product manager who recently moved from Seattle.",
            "It's nice that Bob joined the team. How is he adapting to the new role?"
        ),
        (
            "Google's new AI lab is located in Mountain View, California.",
            "Mountain View is Google's headquarters. The AI lab must be doing cutting-edge research."
        ),
    ]

    for i, (user_input, ai_output) in enumerate(conversation_data, 1):
        print(f"\n{'='*60}")
        print(f"Interaction {i}:")
        print(f"User: {user_input}")

        memory.save_context(
            {"input": user_input},
            {"output": ai_output}
        )

        print(f"AI: {ai_output}")

        # Show extracted entities
        print(f"\n📋 Entity Store:")
        print(memory.entity_store.store)
        print("-" * 60)

    # Query specific entities
    print("\n" + "=" * 60)
    print("QUERYING ENTITY INFORMATION")
    print("=" * 60)

    entities_to_query = ["Alice", "Bob", "Google", "San Francisco"]

    for entity in entities_to_query:
        entity_info = memory.entity_store.get(entity, "No information")
        print(f"\n🔍 {entity}:")
        print(f"   {entity_info}")

    print("\n" + "=" * 60)
    print("INTEGRATED WITH CONVERSATION CHAIN")
    print("=" * 60)

    conversation = ConversationChain(
        llm=llm,
        memory=ConversationEntityMemory(llm=llm),
        verbose=True
    )

    # Build up entity knowledge through conversation
    interactions = [
        "Hi! Let me tell you about my team. Sarah is our tech lead, she's been coding for 15 years.",
        "We also have Mike, a DevOps engineer who specializes in Kubernetes.",
        "Our company, TechStart, is based in Austin, Texas.",
        "Sarah recently launched a new microservices architecture for our platform.",
        "What do you know about Sarah?",  # Should recall Sarah's information
    ]

    for interaction in interactions:
        print(f"\n{'='*60}")
        response = conversation.predict(input=interaction)
        print(f"User: {interaction}")
        print(f"Bot: {response}")

    # Show final entity store
    print("\n" + "=" * 60)
    print("FINAL ENTITY KNOWLEDGE BASE")
    print("=" * 60)
    print(conversation.memory.entity_store.store)

    print("\n" + "=" * 60)
    print("ADVANCED: ENTITY MEMORY WITH CUSTOM EXTRACTION")
    print("=" * 60)

    # Complex scenario with multiple entities and relationships
    complex_memory = ConversationEntityMemory(llm=llm)

    complex_scenario = [
        {
            "input": "Dr. Johnson is a renowned cardiologist at Memorial Hospital in Chicago.",
            "output": "Dr. Johnson sounds like an experienced medical professional."
        },
        {
            "input": "He pioneered a new treatment for heart disease in 2020.",
            "output": "That's a significant medical advancement!"
        },
        {
            "input": "His research team includes Dr. Smith and Dr. Chen from Stanford University.",
            "output": "Having collaborators from Stanford adds great expertise to the research."
        },
        {
            "input": "Memorial Hospital is one of the top-ranked hospitals in the Midwest.",
            "output": "Top-ranked hospitals attract the best medical talent."
        },
        {
            "input": "The treatment has helped over 5000 patients since its introduction.",
            "output": "That's an impressive number of patients who have benefited."
        },
    ]

    for item in complex_scenario:
        complex_memory.save_context(
            {"input": item["input"]},
            {"output": item["output"]}
        )

    print("\nExtracted Entities and Their Information:")
    print("-" * 60)
    for entity, info in complex_memory.entity_store.store.items():
        print(f"\n🏷️  {entity}:")
        print(f"   {info}")

    # Test entity recall
    print("\n" + "=" * 60)
    print("TESTING ENTITY RECALL")
    print("=" * 60)

    test_memory = ConversationEntityMemory(llm=llm)

    # Add information about a person
    test_memory.save_context(
        {"input": "Emma is a data scientist who graduated from MIT in 2018."},
        {"output": "MIT has an excellent data science program!"}
    )

    test_memory.save_context(
        {"input": "She specializes in natural language processing and computer vision."},
        {"output": "Those are both exciting areas of AI research."}
    )

    test_memory.save_context(
        {"input": "Emma published three papers at NeurIPS last year."},
        {"output": "NeurIPS is a prestigious conference. Publishing three papers is impressive!"}
    )

    # Now query for Emma
    emma_context = test_memory.load_memory_variables({"input": "Tell me about Emma"})

    print("\n🔍 Query: 'Tell me about Emma'")
    print("\n📚 Retrieved Entity Context:")
    print(emma_context)

    print("\n" + "=" * 60)
    print("ENTITY MEMORY FEATURES")
    print("=" * 60)
    print("✓ Automatic entity extraction from conversation")
    print("✓ Maintains fact-based knowledge about entities")
    print("✓ Links related entities (people, places, organizations)")
    print("✓ Enables personalized responses based on entity knowledge")
    print("✓ Scales better than full conversation history")

if __name__ == "__main__":
    print("\n" + "🏷️  EntityMemory Demo 🏷️".center(60))
    print("=" * 60)
    demo_entity_memory()
    print("\n✅ Demo completed successfully!")
