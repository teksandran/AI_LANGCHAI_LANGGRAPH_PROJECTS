"""
ConversationBufferWindowMemory - Keeps only the last K interactions
Uses a sliding window to maintain recent context
"""

from langchain.memory import ConversationBufferWindowMemory
from langchain.chains import ConversationChain
from langchain_openai import ChatOpenAI
import os
from dotenv import load_dotenv

load_dotenv()

def demo_conversation_buffer_window_memory():
    """
    ConversationBufferWindowMemory keeps only the last K conversation turns.
    Best for: Long conversations, token limit management, recent context focus
    Limitations: Loses older context, may forget earlier information
    """

    print("=" * 60)
    print("STANDALONE MEMORY WITH WINDOW SIZE = 2")
    print("=" * 60)

    # Create memory with window size of 2 (keeps last 2 interactions)
    memory = ConversationBufferWindowMemory(k=2)

    # Add multiple interactions
    interactions = [
        ("My name is Alice", "Nice to meet you, Alice!"),
        ("I live in New York", "New York is a great city!"),
        ("I work as a data scientist", "That's an interesting profession!"),
        ("I like Python programming", "Python is excellent for data science!"),
        ("What's my name?", "Based on our conversation, I don't have that information in my current window."),
    ]

    for user_input, ai_output in interactions:
        memory.save_context({"input": user_input}, {"output": ai_output})
        print(f"\n➡️  User: {user_input}")
        print(f"🤖 AI: {ai_output}")
        print(f"\n📝 Current Memory Window:")
        print(memory.load_memory_variables({})["history"])
        print("-" * 60)

    print("\n" + "=" * 60)
    print("NOTICE: Early messages (name, location) are forgotten!")
    print("=" * 60)

    # Option 2: Using with LLM
    print("\n" + "=" * 60)
    print("INTEGRATED WITH LLM CHAIN (Window Size = 3)")
    print("=" * 60)

    llm = ChatOpenAI(temperature=0.7, model="gpt-3.5-turbo")

    conversation = ConversationChain(
        llm=llm,
        memory=ConversationBufferWindowMemory(k=3),
        verbose=True
    )

    # Simulate a long conversation
    topics = [
        "Hi! I'm learning about AI agents.",
        "I'm particularly interested in LangChain.",
        "I also want to learn about prompt engineering.",
        "And I'm curious about vector databases.",
        "Can you remind me what I said I was learning about first?",  # This should be forgotten
    ]

    for topic in topics:
        print(f"\n{'='*60}")
        response = conversation.predict(input=topic)
        print(f"User: {topic}")
        print(f"Bot: {response}")

    # Demonstrate different window sizes
    print("\n" + "=" * 60)
    print("COMPARING DIFFERENT WINDOW SIZES")
    print("=" * 60)

    test_conversation = [
        ("Message 1: My favorite color is blue", "Great choice!"),
        ("Message 2: I have a dog named Max", "Dogs are wonderful!"),
        ("Message 3: I enjoy hiking", "Hiking is a great activity!"),
        ("Message 4: I work in tech", "The tech industry is exciting!"),
    ]

    for k in [1, 2, 3]:
        print(f"\n--- Window Size K={k} ---")
        mem = ConversationBufferWindowMemory(k=k)

        for user_msg, ai_msg in test_conversation:
            mem.save_context({"input": user_msg}, {"output": ai_msg})

        print(f"Memory retained: {mem.load_memory_variables({})['history']}")

if __name__ == "__main__":
    print("\n" + "🪟 ConversationBufferWindowMemory Demo 🪟".center(60))
    print("=" * 60)
    demo_conversation_buffer_window_memory()
    print("\n✅ Demo completed successfully!")
