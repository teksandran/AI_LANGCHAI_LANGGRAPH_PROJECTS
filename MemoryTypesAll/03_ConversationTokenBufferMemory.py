"""
ConversationTokenBufferMemory - Keeps conversation within token limit
Maintains conversation history up to a maximum token count
"""

from langchain.memory import ConversationTokenBufferMemory
from langchain.chains import ConversationChain
from langchain_openai import ChatOpenAI
import os
from dotenv import load_dotenv

load_dotenv()

def demo_conversation_token_buffer_memory():
    """
    ConversationTokenBufferMemory keeps conversation within token limits.
    Best for: Managing API costs, preventing token limit errors
    Limitations: May cut off mid-conversation, needs LLM for token counting
    """

    llm = ChatOpenAI(temperature=0.7, model="gpt-3.5-turbo")

    print("=" * 60)
    print("TOKEN BUFFER WITH MAX 100 TOKENS")
    print("=" * 60)

    # Create memory with max token limit
    memory = ConversationTokenBufferMemory(
        llm=llm,
        max_token_limit=100
    )

    # Add conversations
    conversations = [
        (
            "Hello! I'm working on a complex machine learning project involving natural language processing.",
            "That sounds exciting! NLP is a fascinating field with many applications."
        ),
        (
            "I'm using transformers and trying to fine-tune BERT for sentiment analysis.",
            "BERT is excellent for sentiment analysis. Have you considered the dataset size?"
        ),
        (
            "I have about 50,000 labeled examples from social media.",
            "That's a good dataset size for fine-tuning!"
        ),
        (
            "What preprocessing steps should I take?",
            "You should tokenize, handle special characters, and normalize the text."
        ),
    ]

    for i, (user_msg, ai_msg) in enumerate(conversations, 1):
        memory.save_context({"input": user_msg}, {"output": ai_msg})
        print(f"\n--- After Interaction {i} ---")
        print(f"User: {user_msg[:50]}...")
        print(f"AI: {ai_msg[:50]}...")

        # Show current memory state
        current_memory = memory.load_memory_variables({})
        print(f"\n📝 Current Memory:")
        print(current_memory["history"][:200] + "..." if len(current_memory["history"]) > 200 else current_memory["history"])
        print(f"💾 Approximate tokens in buffer: {len(current_memory['history'].split()) * 1.3:.0f}")
        print("-" * 60)

    print("\n" + "=" * 60)
    print("INTEGRATED WITH CONVERSATION CHAIN")
    print("=" * 60)

    conversation = ConversationChain(
        llm=llm,
        memory=ConversationTokenBufferMemory(llm=llm, max_token_limit=150),
        verbose=True
    )

    # Have a conversation that will exceed token limit
    prompts = [
        "Tell me about Python programming language and its main features.",
        "What are some popular Python frameworks for web development?",
        "How does Django compare to Flask?",
        "What did I ask you about first?",  # Testing if early context is retained
    ]

    for prompt in prompts:
        print(f"\n{'='*60}")
        response = conversation.predict(input=prompt)
        print(f"User: {prompt}")
        print(f"Bot: {response[:100]}...")

    # Demonstrate different token limits
    print("\n" + "=" * 60)
    print("COMPARING DIFFERENT TOKEN LIMITS")
    print("=" * 60)

    test_messages = [
        ("Short message 1", "Response 1"),
        ("This is a medium length message about various topics", "This is a medium response"),
        ("This is a longer message that contains more information about several different topics including AI, ML, and data science", "Here's a comprehensive response covering multiple aspects"),
        ("Another message", "Another response"),
    ]

    for max_tokens in [50, 100, 200]:
        print(f"\n--- Max Token Limit: {max_tokens} ---")
        mem = ConversationTokenBufferMemory(llm=llm, max_token_limit=max_tokens)

        for user_msg, ai_msg in test_messages:
            mem.save_context({"input": user_msg}, {"output": ai_msg})

        final_memory = mem.load_memory_variables({})
        print(f"Memory length: {len(final_memory['history'])} characters")
        print(f"Memory preview: {final_memory['history'][:100]}...")

    # Show return_messages format
    print("\n" + "=" * 60)
    print("USING MESSAGE FORMAT (for Chat Models)")
    print("=" * 60)

    memory_msgs = ConversationTokenBufferMemory(
        llm=llm,
        max_token_limit=100,
        return_messages=True
    )

    memory_msgs.save_context(
        {"input": "What is LangChain?"},
        {"output": "LangChain is a framework for developing applications powered by language models."}
    )

    print("Memory as messages:")
    print(memory_msgs.load_memory_variables({}))

if __name__ == "__main__":
    print("\n" + "🎫 ConversationTokenBufferMemory Demo 🎫".center(60))
    print("=" * 60)
    demo_conversation_token_buffer_memory()
    print("\n✅ Demo completed successfully!")
