"""
ConversationBufferMemory - Stores all conversation history in memory
Simple memory that keeps full conversation context
"""

from langchain.memory import ConversationBufferMemory
from langchain.chains import ConversationChain
from langchain_openai import ChatOpenAI
import os
from dotenv import load_dotenv

load_dotenv()

def demo_conversation_buffer_memory():
    """
    ConversationBufferMemory stores the entire conversation history.
    Best for: Short conversations, debugging, when full context is needed
    Limitations: Memory grows indefinitely, can exceed token limits
    """

    # Initialize the memory
    memory = ConversationBufferMemory()

    # Option 1: Using memory standalone
    print("=" * 60)
    print("STANDALONE MEMORY USAGE")
    print("=" * 60)

    # Manually save context
    memory.save_context(
        {"input": "Hi, my name is Alice"},
        {"output": "Hello Alice! Nice to meet you. How can I help you today?"}
    )
    memory.save_context(
        {"input": "What's my name?"},
        {"output": "Your name is Alice!"}
    )

    # Load memory variables
    print("\nMemory Contents:")
    print(memory.load_memory_variables({}))

    # Option 2: Using with LangChain conversation chain
    print("\n" + "=" * 60)
    print("INTEGRATED WITH LLM CHAIN")
    print("=" * 60)

    llm = ChatOpenAI(temperature=0.7, model="gpt-3.5-turbo")

    conversation = ConversationChain(
        llm=llm,
        memory=ConversationBufferMemory(),
        verbose=True
    )

    # Have a conversation
    response1 = conversation.predict(input="Hi! I'm working on a Python project about machine learning.")
    print(f"\nBot: {response1}")

    response2 = conversation.predict(input="What am I working on?")
    print(f"\nBot: {response2}")

    response3 = conversation.predict(input="Can you suggest some good ML libraries?")
    print(f"\nBot: {response3}")

    # Show the buffer contents
    print("\n" + "=" * 60)
    print("FINAL MEMORY STATE")
    print("=" * 60)
    print(conversation.memory.buffer)

    # Option 3: Using with return_messages=True (for chat models)
    print("\n" + "=" * 60)
    print("MESSAGE FORMAT (for Chat Models)")
    print("=" * 60)

    memory_with_messages = ConversationBufferMemory(return_messages=True)
    memory_with_messages.save_context(
        {"input": "Hello!"},
        {"output": "Hi there!"}
    )
    memory_with_messages.save_context(
        {"input": "How are you?"},
        {"output": "I'm doing great!"}
    )

    print("\nMemory as messages:")
    print(memory_with_messages.load_memory_variables({}))

if __name__ == "__main__":
    print("\n" + "🧠 ConversationBufferMemory Demo 🧠".center(60))
    print("=" * 60)
    demo_conversation_buffer_memory()
    print("\n✅ Demo completed successfully!")
