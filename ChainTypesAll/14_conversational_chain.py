"""
14. ConversationalChain - Chat with memory
"""

from langchain.chains import ConversationChain
from langchain.memory import ConversationBufferMemory, ConversationSummaryMemory
from langchain_openai import ChatOpenAI
from dotenv import load_dotenv

load_dotenv()

def run_conversational_chain():
    """ConversationalChain example with different memory types"""

    llm = ChatOpenAI(temperature=0.7, model="gpt-3.5-turbo")

    print("=== ConversationalChain Example ===\n")

    # Example 1: Basic conversation with buffer memory
    print("1. CONVERSATION WITH BUFFER MEMORY:")
    memory = ConversationBufferMemory()
    conversation = ConversationChain(
        llm=llm,
        memory=memory,
        verbose=True
    )

    conversation_flow = [
        "Hi, my name is Alice.",
        "What's 2+2?",
        "What's my name?",
        "What did I ask you to calculate?"
    ]

    for user_input in conversation_flow:
        print(f"\nUser: {user_input}")
        response = conversation.predict(input=user_input)
        print(f"AI: {response}")

    # Example 2: Conversation with summary memory
    print("\n\n2. CONVERSATION WITH SUMMARY MEMORY:")
    summary_memory = ConversationSummaryMemory(llm=llm)
    summary_conversation = ConversationChain(
        llm=llm,
        memory=summary_memory,
        verbose=True
    )

    long_conversation = [
        "I'm planning a trip to Japan next month.",
        "I'm interested in visiting Tokyo, Kyoto, and Osaka.",
        "What's the weather like in Japan in spring?",
        "Can you remind me which cities I mentioned?"
    ]

    for user_input in long_conversation:
        print(f"\nUser: {user_input}")
        response = summary_conversation.predict(input=user_input)
        print(f"AI: {response}")

    # Show the memory
    print("\n\nMemory summary:")
    print(summary_memory.load_memory_variables({}))

if __name__ == "__main__":
    run_conversational_chain()
