"""
Message-Specific Prompt Templates
Demonstrates: HumanMessagePromptTemplate, SystemMessagePromptTemplate,
              AIMessagePromptTemplate, MessagesPlaceholder
"""

from langchain.prompts import (
    ChatPromptTemplate,
    HumanMessagePromptTemplate,
    SystemMessagePromptTemplate,
    AIMessagePromptTemplate,
    MessagesPlaceholder
)
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
from langchain_openai import ChatOpenAI
from langchain_core.output_parsers import StrOutputParser
from typing import List
import os
from dotenv import load_dotenv

load_dotenv()

# ============================================================================
# 1. HumanMessagePromptTemplate
# ============================================================================

def example_human_message_template():
    """Create prompts specifically for human messages"""
    print("\n=== 1. HumanMessagePromptTemplate Example ===")

    # Create individual message templates
    human_template = HumanMessagePromptTemplate.from_template(
        "I need help with {task}. Please provide {detail_level} details."
    )

    # Format the message
    message = human_template.format(
        task="deploying a web application",
        detail_level="step-by-step"
    )

    print(f"Type: {message.type}")
    print(f"Content: {message.content}")


# ============================================================================
# 2. SystemMessagePromptTemplate
# ============================================================================

def example_system_message_template():
    """Create system message prompts for setting context"""
    print("\n=== 2. SystemMessagePromptTemplate Example ===")

    system_template = SystemMessagePromptTemplate.from_template(
        """You are a {role} with {experience} years of experience.
Your communication style is {style}.
You specialize in {specialization}."""
    )

    message = system_template.format(
        role="Senior Software Architect",
        experience="15",
        style="clear and technical",
        specialization="microservices and cloud architecture"
    )

    print(f"Type: {message.type}")
    print(f"Content: {message.content}")


# ============================================================================
# 3. AIMessagePromptTemplate
# ============================================================================

def example_ai_message_template():
    """Create AI message templates for multi-turn conversations"""
    print("\n=== 3. AIMessagePromptTemplate Example ===")

    ai_template = AIMessagePromptTemplate.from_template(
        "I understand you're asking about {topic}. Let me help you with that."
    )

    message = ai_template.format(topic="Python decorators")

    print(f"Type: {message.type}")
    print(f"Content: {message.content}")


# ============================================================================
# 4. MessagesPlaceholder - Dynamic conversation history
# ============================================================================

def example_messages_placeholder():
    """Use MessagesPlaceholder for dynamic chat history"""
    print("\n=== 4. MessagesPlaceholder Example ===")

    # Create a prompt with placeholder for chat history
    prompt = ChatPromptTemplate.from_messages([
        SystemMessagePromptTemplate.from_template(
            "You are a helpful AI assistant. Your name is {name}."
        ),
        MessagesPlaceholder(variable_name="chat_history"),
        HumanMessagePromptTemplate.from_template("{input}")
    ])

    # Simulate chat history
    chat_history = [
        HumanMessage(content="Hi, what's your name?"),
        AIMessage(content="Hello! My name is Assistant. How can I help you today?"),
        HumanMessage(content="Can you help me with Python?"),
        AIMessage(content="Of course! I'd be happy to help with Python. What do you need?")
    ]

    # Format with history
    messages = prompt.format_messages(
        name="CodeHelper",
        chat_history=chat_history,
        input="Can you explain list comprehensions?"
    )

    print("Full conversation:")
    for i, msg in enumerate(messages, 1):
        print(f"\n{i}. [{msg.type}] {msg.content}")


# ============================================================================
# 5. Complete Chat Example with All Message Types
# ============================================================================

def example_complete_chat():
    """Combine all message types in a real conversation"""
    print("\n=== 5. Complete Chat Example ===")

    # Create comprehensive chat prompt
    chat_prompt = ChatPromptTemplate.from_messages([
        SystemMessagePromptTemplate.from_template(
            "You are {assistant_name}, a {role}. Respond in a {tone} tone."
        ),
        MessagesPlaceholder(variable_name="history", optional=True),
        HumanMessagePromptTemplate.from_template("{user_input}")
    ])

    # Example 1: Without history
    print("\n--- Without Chat History ---")
    messages = chat_prompt.format_messages(
        assistant_name="TechBot",
        role="technical support specialist",
        tone="friendly and patient",
        user_input="How do I reset my password?"
    )

    for msg in messages:
        print(f"[{msg.type}] {msg.content}\n")

    # Example 2: With history
    print("\n--- With Chat History ---")
    history = [
        HumanMessage(content="What services do you offer?"),
        AIMessage(content="We offer 24/7 technical support, account management, and troubleshooting assistance."),
    ]

    messages = chat_prompt.format_messages(
        assistant_name="TechBot",
        role="technical support specialist",
        tone="friendly and patient",
        history=history,
        user_input="How do I reset my password?"
    )

    for msg in messages:
        print(f"[{msg.type}] {msg.content}\n")


# ============================================================================
# 6. Conversational Chain with Memory
# ============================================================================

def example_conversational_chain():
    """Build a conversational chain with message templates"""
    print("\n=== 6. Conversational Chain with LLM ===")

    # Create the prompt
    prompt = ChatPromptTemplate.from_messages([
        SystemMessagePromptTemplate.from_template(
            "You are a helpful coding assistant. Keep your responses concise."
        ),
        MessagesPlaceholder(variable_name="messages"),
        HumanMessagePromptTemplate.from_template("{input}")
    ])

    llm = ChatOpenAI(temperature=0.7, model="gpt-3.5-turbo")
    output_parser = StrOutputParser()

    # Create chain
    chain = prompt | llm | output_parser

    # Simulate conversation
    conversation_history = []

    queries = [
        "What is a Python decorator?",
        "Can you show me a simple example?",
        "How would I use it to time a function?"
    ]

    try:
        for query in queries:
            print(f"\nUser: {query}")

            response = chain.invoke({
                "messages": conversation_history,
                "input": query
            })

            print(f"Assistant: {response}")

            # Update history
            conversation_history.append(HumanMessage(content=query))
            conversation_history.append(AIMessage(content=response))

    except Exception as e:
        print(f"Note: This requires OpenAI API key. Error: {e}")


# ============================================================================
# 7. Advanced: Custom Message Types
# ============================================================================

def example_custom_message_types():
    """Use different message types for specialized scenarios"""
    print("\n=== 7. Advanced Message Types ===")

    from langchain_core.messages import FunctionMessage, ToolMessage

    # Create a prompt that includes function/tool messages
    prompt = ChatPromptTemplate.from_messages([
        SystemMessage(content="You are an AI that can call functions."),
        MessagesPlaceholder(variable_name="conversation"),
        HumanMessage(content="{input}")
    ])

    # Simulate a conversation with function calls
    conversation = [
        HumanMessage(content="What's the weather in Paris?"),
        AIMessage(
            content="",
            additional_kwargs={
                "function_call": {
                    "name": "get_weather",
                    "arguments": '{"location": "Paris"}'
                }
            }
        ),
        FunctionMessage(
            name="get_weather",
            content='{"temperature": 72, "condition": "sunny"}'
        ),
        AIMessage(content="The weather in Paris is sunny with a temperature of 72°F.")
    ]

    messages = prompt.format_messages(
        conversation=conversation,
        input="What about London?"
    )

    print("Conversation with function calls:")
    for msg in messages:
        print(f"\n[{msg.__class__.__name__}]")
        print(f"Content: {msg.content}")
        if hasattr(msg, 'additional_kwargs') and msg.additional_kwargs:
            print(f"Additional: {msg.additional_kwargs}")


# ============================================================================
# 8. MessagesPlaceholder with Optional History
# ============================================================================

def example_optional_history():
    """Handle optional chat history gracefully"""
    print("\n=== 8. Optional History Example ===")

    prompt = ChatPromptTemplate.from_messages([
        SystemMessage(content="You are a helpful assistant."),
        MessagesPlaceholder(variable_name="history", optional=True),
        HumanMessage(content="{question}")
    ])

    # Works without history
    print("--- Without history (optional=True) ---")
    messages = prompt.format_messages(question="What is Python?")
    print(f"Number of messages: {len(messages)}")
    for msg in messages:
        print(f"[{msg.type}] {msg.content[:50]}...")

    # Works with history
    print("\n--- With history ---")
    history = [
        HumanMessage(content="Hi!"),
        AIMessage(content="Hello! How can I help?")
    ]
    messages = prompt.format_messages(history=history, question="What is Python?")
    print(f"Number of messages: {len(messages)}")
    for msg in messages:
        print(f"[{msg.type}] {msg.content[:50]}...")


# ============================================================================
# Main execution
# ============================================================================

if __name__ == "__main__":
    print("=" * 80)
    print("MESSAGE-SPECIFIC PROMPT TEMPLATES")
    print("=" * 80)

    # Run examples
    example_human_message_template()
    example_system_message_template()
    example_ai_message_template()
    example_messages_placeholder()
    example_complete_chat()
    example_conversational_chain()
    example_custom_message_types()
    example_optional_history()

    print("\n" + "=" * 80)
    print("All message prompt examples completed!")
    print("=" * 80)
