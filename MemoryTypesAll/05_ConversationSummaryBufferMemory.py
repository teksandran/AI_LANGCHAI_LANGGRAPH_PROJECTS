"""
ConversationSummaryBufferMemory - Combines summary and buffer approaches
Keeps recent messages in full, summarizes older messages
"""

from langchain.memory import ConversationSummaryBufferMemory
from langchain.chains import ConversationChain
from langchain_openai import ChatOpenAI
import os
from dotenv import load_dotenv

load_dotenv()

def demo_conversation_summary_buffer_memory():
    """
    ConversationSummaryBufferMemory combines buffering and summarization.
    Best for: Balance between detail and efficiency, long conversations
    Limitations: More complex, requires LLM for summarization
    """

    llm = ChatOpenAI(temperature=0, model="gpt-3.5-turbo")

    print("=" * 60)
    print("SUMMARY BUFFER WITH MAX TOKEN LIMIT = 150")
    print("=" * 60)

    # Create memory that keeps recent messages and summarizes old ones
    memory = ConversationSummaryBufferMemory(
        llm=llm,
        max_token_limit=150
    )

    # Long conversation
    conversation_history = [
        (
            "Hi! I'm starting a new startup in the fintech space. We're building a payment processing platform.",
            "That's exciting! The fintech space is booming. What specific payment processing features are you focusing on?"
        ),
        (
            "We want to support multiple currencies, real-time fraud detection, and instant settlements.",
            "Those are crucial features for a modern payment platform. Real-time fraud detection will be especially important for gaining trust."
        ),
        (
            "Yes, we're planning to use machine learning for fraud detection. What algorithms would you recommend?",
            "For fraud detection, consider Random Forests, XGBoost, or Neural Networks. Ensemble methods often work well for this use case."
        ),
        (
            "Great! We also need to ensure PCI DSS compliance. What are the key requirements?",
            "PCI DSS has 12 main requirements including secure network architecture, encryption of cardholder data, and regular security testing."
        ),
        (
            "How should we handle API rate limiting?",
            "Implement token bucket or leaky bucket algorithms, and provide clear rate limit headers in your API responses."
        ),
        (
            "What about our database architecture?",
            "For payment data, consider a combination of PostgreSQL for transactional data and Redis for caching and rate limiting."
        ),
        (
            "Should we use microservices?",
            "Microservices can help with scaling payment processing, fraud detection, and settlement services independently."
        ),
        (
            "What was my startup about again?",  # Testing if summarized context is retained
            "Your startup is in the fintech space, building a payment processing platform with multi-currency support, fraud detection, and instant settlements."
        ),
    ]

    for i, (user_msg, ai_msg) in enumerate(conversation_history, 1):
        print(f"\n{'='*60}")
        print(f"Interaction {i}:")
        print(f"User: {user_msg[:70]}...")
        print(f"AI: {ai_msg[:70]}...")

        memory.save_context({"input": user_msg}, {"output": ai_msg})

        # Show the memory state
        memory_state = memory.load_memory_variables({})
        print(f"\n📝 Memory State:")
        print(memory_state["history"][:300] + "..." if len(memory_state["history"]) > 300 else memory_state["history"])
        print("-" * 60)

    print("\n" + "=" * 60)
    print("NOTICE: Early messages summarized, recent messages in full")
    print("=" * 60)

    # Show internal state
    print(f"\nMoving Summary: {memory.moving_summary_buffer}")
    print(f"\nRecent Messages Buffer:")
    for msg in memory.chat_memory.messages[-4:]:
        print(f"  - {msg.type}: {msg.content[:50]}...")

    print("\n" + "=" * 60)
    print("INTEGRATED WITH CONVERSATION CHAIN")
    print("=" * 60)

    conversation = ConversationChain(
        llm=llm,
        memory=ConversationSummaryBufferMemory(
            llm=llm,
            max_token_limit=200
        ),
        verbose=True
    )

    # Extended conversation
    prompts = [
        "I'm learning about deep learning. Can you explain neural networks?",
        "What's the difference between CNN and RNN?",
        "How does backpropagation work?",
        "What are some popular deep learning frameworks?",
        "I'm particularly interested in computer vision applications.",
        "What datasets should I use for practice?",
        "Can you remind me what I'm learning about?",
    ]

    for prompt in prompts:
        print(f"\n{'='*60}")
        response = conversation.predict(input=prompt)
        print(f"User: {prompt}")
        print(f"Bot: {response[:100]}...")

    # Compare different configurations
    print("\n" + "=" * 60)
    print("COMPARING DIFFERENT MAX TOKEN LIMITS")
    print("=" * 60)

    test_conversation = [
        ("Tell me about Python", "Python is a high-level programming language."),
        ("What about its history?", "Python was created by Guido van Rossum in 1991."),
        ("What are its main features?", "Python has dynamic typing, automatic memory management, and extensive libraries."),
        ("Is it good for beginners?", "Yes, Python is excellent for beginners due to its clear syntax."),
        ("What about performance?", "Python is slower than compiled languages but offers great productivity."),
    ]

    for max_tokens in [100, 200, 300]:
        print(f"\n--- Max Token Limit: {max_tokens} ---")
        mem = ConversationSummaryBufferMemory(llm=llm, max_token_limit=max_tokens)

        for user_msg, ai_msg in test_conversation:
            mem.save_context({"input": user_msg}, {"output": ai_msg})

        final_state = mem.load_memory_variables({})
        print(f"Memory length: {len(final_state['history'])} characters")
        print(f"Has summary: {'System:' in final_state['history']}")
        print(f"Preview: {final_state['history'][:150]}...")

    # Demonstrate message format
    print("\n" + "=" * 60)
    print("USING MESSAGE FORMAT")
    print("=" * 60)

    memory_msgs = ConversationSummaryBufferMemory(
        llm=llm,
        max_token_limit=100,
        return_messages=True
    )

    memory_msgs.save_context(
        {"input": "What is LangChain?"},
        {"output": "LangChain is a framework for building LLM applications."}
    )
    memory_msgs.save_context(
        {"input": "What can it do?"},
        {"output": "It provides tools for chains, agents, memory, and more."}
    )

    print("Memory as messages:")
    messages = memory_msgs.load_memory_variables({})
    for msg in messages.get("history", []):
        print(f"  {msg}")

if __name__ == "__main__":
    print("\n" + "🔄 ConversationSummaryBufferMemory Demo 🔄".center(60))
    print("=" * 60)
    demo_conversation_summary_buffer_memory()
    print("\n✅ Demo completed successfully!")
