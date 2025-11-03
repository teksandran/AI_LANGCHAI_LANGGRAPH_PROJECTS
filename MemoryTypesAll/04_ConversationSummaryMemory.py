"""
ConversationSummaryMemory - Summarizes conversation over time
Uses LLM to create progressive summaries of the conversation
"""

from langchain.memory import ConversationSummaryMemory
from langchain.chains import ConversationChain
from langchain_openai import ChatOpenAI
import os
from dotenv import load_dotenv

load_dotenv()

def demo_conversation_summary_memory():
    """
    ConversationSummaryMemory creates a summary of the conversation over time.
    Best for: Long conversations, maintaining context efficiently, cost optimization
    Limitations: Requires LLM calls for summarization, may lose specific details
    """

    llm = ChatOpenAI(temperature=0, model="gpt-3.5-turbo")

    print("=" * 60)
    print("STANDALONE SUMMARY MEMORY")
    print("=" * 60)

    memory = ConversationSummaryMemory(llm=llm)

    # Simulate a detailed conversation
    conversation_history = [
        (
            "Hi, I'm Alice and I'm a software engineer working at TechCorp. I specialize in Python and machine learning.",
            "Hello Alice! It's great to meet you. Software engineering and ML are exciting fields. How can I assist you today?"
        ),
        (
            "I'm working on a project to build a recommendation system for our e-commerce platform. We have about 1 million products.",
            "That's an impressive scale! For a recommendation system with that many products, you'll want to consider collaborative filtering or content-based approaches. What type of data do you have available?"
        ),
        (
            "We have user purchase history, browsing behavior, and product metadata. I'm thinking of using a neural network approach.",
            "Excellent! With that rich data, a neural collaborative filtering approach could work well. You might want to look into techniques like matrix factorization or deep learning models like Neural Collaborative Filtering (NCF)."
        ),
        (
            "That sounds good. What about the cold start problem for new users and products?",
            "Great question! For cold start, you can use content-based filtering for new products, and for new users, you might use popularity-based recommendations initially, then switch to personalized recommendations as you gather data."
        ),
    ]

    for i, (user_msg, ai_msg) in enumerate(conversation_history, 1):
        print(f"\n{'='*60}")
        print(f"Interaction {i}:")
        print(f"User: {user_msg}")
        print(f"AI: {ai_msg}")

        memory.save_context({"input": user_msg}, {"output": ai_msg})

        # Show the evolving summary
        print(f"\n📝 Current Summary:")
        summary = memory.load_memory_variables({})
        print(summary["history"])
        print("-" * 60)

    print("\n" + "=" * 60)
    print("INTEGRATED WITH CONVERSATION CHAIN")
    print("=" * 60)

    conversation = ConversationChain(
        llm=llm,
        memory=ConversationSummaryMemory(llm=llm),
        verbose=True
    )

    # Long conversation that would normally exceed token limits
    prompts = [
        "I'm planning a trip to Japan. I'm interested in technology, traditional culture, and food.",
        "I have 10 days for the trip. Should I focus on just Tokyo or visit multiple cities?",
        "What about Kyoto? I've heard it has amazing temples.",
        "I'm vegetarian. Will I be able to find good food options?",
        "What did I say I was interested in at the beginning?",  # Testing summary retention
    ]

    for prompt in prompts:
        print(f"\n{'='*60}")
        response = conversation.predict(input=prompt)
        print(f"User: {prompt}")
        print(f"Bot: {response}")

    # Show final summary
    print("\n" + "=" * 60)
    print("FINAL CONVERSATION SUMMARY")
    print("=" * 60)
    print(conversation.memory.load_memory_variables({})["history"])

    # Demonstrate with different scenarios
    print("\n" + "=" * 60)
    print("TECHNICAL DISCUSSION SUMMARY")
    print("=" * 60)

    tech_memory = ConversationSummaryMemory(llm=llm)

    tech_conversation = [
        (
            "I need to design a microservices architecture for a banking application.",
            "I'll help you with that. Key considerations include security, scalability, and data consistency."
        ),
        (
            "We'll need services for accounts, transactions, notifications, and authentication.",
            "Those are good service boundaries. You'll want to implement API gateways and service discovery."
        ),
        (
            "How should we handle distributed transactions?",
            "Consider using the Saga pattern or event-driven architecture with message queues."
        ),
        (
            "What about service-to-service authentication?",
            "Use OAuth 2.0 with JWT tokens or mutual TLS for service-to-service auth."
        ),
    ]

    for user_msg, ai_msg in tech_conversation:
        tech_memory.save_context({"input": user_msg}, {"output": ai_msg})

    print("Summary of Technical Discussion:")
    print(tech_memory.load_memory_variables({})["history"])

    # Compare buffer vs summary
    print("\n" + "=" * 60)
    print("COMPARISON: BUFFER vs SUMMARY")
    print("=" * 60)

    from langchain.memory import ConversationBufferMemory

    buffer_mem = ConversationBufferMemory()
    summary_mem = ConversationSummaryMemory(llm=llm)

    test_convo = [
        ("What is machine learning?", "Machine learning is a subset of AI where systems learn from data."),
        ("What are the main types?", "The main types are supervised, unsupervised, and reinforcement learning."),
        ("Can you explain supervised learning?", "Supervised learning uses labeled data to train models to make predictions."),
    ]

    for user, ai in test_convo:
        buffer_mem.save_context({"input": user}, {"output": ai})
        summary_mem.save_context({"input": user}, {"output": ai})

    buffer_content = buffer_mem.load_memory_variables({})["history"]
    summary_content = summary_mem.load_memory_variables({})["history"]

    print(f"Buffer Memory (length: {len(buffer_content)}):")
    print(buffer_content)
    print(f"\nSummary Memory (length: {len(summary_content)}):")
    print(summary_content)
    print(f"\n💡 Space saved: {len(buffer_content) - len(summary_content)} characters")

if __name__ == "__main__":
    print("\n" + "📋 ConversationSummaryMemory Demo 📋".center(60))
    print("=" * 60)
    demo_conversation_summary_memory()
    print("\n✅ Demo completed successfully!")
