"""
Basic Memory Types in LangChain (Python)

This file demonstrates the fundamental memory types:
1. ConversationBufferMemory
2. ConversationBufferWindowMemory
3. ConversationSummaryMemory
4. ConversationTokenBufferMemory
"""

import os
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain.chains import ConversationChain
from langchain.memory import (
    ConversationBufferMemory,
    ConversationBufferWindowMemory,
    ConversationSummaryMemory,
    ConversationTokenBufferMemory,
)

# Load environment variables
load_dotenv()

# Initialize LLM
llm = ChatOpenAI(
    temperature=0.7,
    model_name="gpt-3.5-turbo",
    openai_api_key=os.getenv("OPENAI_API_KEY")
)


def demonstrate_buffer_memory():
    """
    1. ConversationBufferMemory
    Stores entire conversation history without any modifications
    Best for: Short conversations where full context is needed
    """
    print("\n" + "=" * 50)
    print("1. ConversationBufferMemory")
    print("=" * 50)
    print("Description: Stores the entire conversation history\n")

    memory = ConversationBufferMemory(
        return_messages=True,
        memory_key="history"
    )

    chain = ConversationChain(
        llm=llm,
        memory=memory,
        verbose=False
    )

    # Conversation 1
    response1 = chain.predict(input="Hi! My name is Alice and I love programming.")
    print("User: Hi! My name is Alice and I love programming.")
    print(f"AI: {response1}")

    # Conversation 2
    response2 = chain.predict(input="What is my name and what do I love?")
    print("\nUser: What is my name and what do I love?")
    print(f"AI: {response2}")

    # Show memory contents
    print("\n--- Memory Contents ---")
    memory_vars = memory.load_memory_variables({})
    for msg in memory_vars['history']:
        print(f"{msg.type}: {msg.content}")


def demonstrate_buffer_window_memory():
    """
    2. ConversationBufferWindowMemory
    Keeps only the last K interactions in memory
    Best for: Long conversations where only recent context matters
    """
    print("\n\n" + "=" * 50)
    print("2. ConversationBufferWindowMemory")
    print("=" * 50)
    print("Description: Keeps only the last K interactions (k=2)\n")

    memory = ConversationBufferWindowMemory(
        k=2,  # Keep only last 2 interactions
        return_messages=True,
        memory_key="history"
    )

    chain = ConversationChain(
        llm=llm,
        memory=memory,
        verbose=False
    )

    # Multiple conversations
    conversations = [
        "My favorite color is blue.",
        "I work as a software engineer.",
        "I live in New York.",
        "What is my favorite color?",  # Should not remember (outside window)
        "Where do I live?",  # Should remember (inside window)
    ]

    for input_text in conversations:
        response = chain.predict(input=input_text)
        print(f"User: {input_text}")
        print(f"AI: {response}\n")

    # Show memory contents
    print("--- Memory Contents (only last 2 interactions) ---")
    memory_vars = memory.load_memory_variables({})
    for msg in memory_vars['history']:
        print(f"{msg.type}: {msg.content}")


def demonstrate_summary_memory():
    """
    3. ConversationSummaryMemory
    Summarizes conversation over time to prevent token overflow
    Best for: Very long conversations where context compression is needed
    """
    print("\n\n" + "=" * 50)
    print("3. ConversationSummaryMemory")
    print("=" * 50)
    print("Description: Summarizes the conversation to save tokens\n")

    memory = ConversationSummaryMemory(
        llm=llm,
        return_messages=False,
        memory_key="history"
    )

    chain = ConversationChain(
        llm=llm,
        memory=memory,
        verbose=False
    )

    # Long conversation
    response1 = chain.predict(
        input="Hi! I am a data scientist working on machine learning projects. "
              "I specialize in natural language processing and computer vision."
    )
    print("User: Hi! I am a data scientist working on ML projects...")
    print(f"AI: {response1}")

    response2 = chain.predict(
        input="I have worked with Python, TensorFlow, PyTorch, and scikit-learn "
              "for the past 5 years."
    )
    print("\nUser: I have worked with Python, TensorFlow, PyTorch...")
    print(f"AI: {response2}")

    response3 = chain.predict(input="Can you summarize what you know about me?")
    print("\nUser: Can you summarize what you know about me?")
    print(f"AI: {response3}")

    # Show memory contents (will be summarized)
    print("\n--- Memory Contents (Summarized) ---")
    memory_vars = memory.load_memory_variables({})
    print(memory_vars['history'])


def demonstrate_token_buffer_memory():
    """
    4. ConversationTokenBufferMemory
    Keeps conversation history within a token limit
    Best for: Managing token costs while maintaining recent context
    """
    print("\n\n" + "=" * 50)
    print("4. ConversationTokenBufferMemory")
    print("=" * 50)
    print("Description: Keeps messages within a token limit (max 100 tokens)\n")

    memory = ConversationTokenBufferMemory(
        llm=llm,
        max_token_limit=100,
        return_messages=True,
        memory_key="history"
    )

    chain = ConversationChain(
        llm=llm,
        memory=memory,
        verbose=False
    )

    # Add multiple messages
    conversations = [
        "I love hiking in the mountains during summer.",
        "My favorite programming language is Python.",
        "I enjoy reading science fiction novels.",
        "What hobbies have I mentioned?",
    ]

    for input_text in conversations:
        response = chain.predict(input=input_text)
        print(f"User: {input_text}")
        print(f"AI: {response}\n")

    # Show memory contents
    print("--- Memory Contents (within token limit) ---")
    memory_vars = memory.load_memory_variables({})
    for msg in memory_vars['history']:
        print(f"{msg.type}: {msg.content}")


def main():
    """Main execution function"""
    print("🧠 LangChain Basic Memory Types Demonstration (Python)")
    print("=" * 60)

    try:
        demonstrate_buffer_memory()
        demonstrate_buffer_window_memory()
        demonstrate_summary_memory()
        demonstrate_token_buffer_memory()

        print("\n\n✅ All basic memory demonstrations completed!")
    except Exception as e:
        print(f"❌ Error: {e}")
        print("Make sure your OPENAI_API_KEY is set in .env file")


if __name__ == "__main__":
    main()
