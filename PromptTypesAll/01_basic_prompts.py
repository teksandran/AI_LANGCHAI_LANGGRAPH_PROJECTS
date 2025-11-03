"""
Basic LangChain Prompt Templates
Demonstrates: PromptTemplate, ChatPromptTemplate, StringPromptTemplate
"""

from langchain.prompts import PromptTemplate, ChatPromptTemplate
from langchain.prompts.base import StringPromptTemplate
from langchain_openai import ChatOpenAI
from typing import List
import os
from dotenv import load_dotenv

load_dotenv()

# ============================================================================
# 1. PromptTemplate - Basic string-based template
# ============================================================================

def example_prompt_template():
    """Simple PromptTemplate with variables"""
    print("\n=== 1. PromptTemplate Example ===")

    # Create a simple prompt template
    template = """You are a helpful assistant. Answer the following question:

Question: {question}
Context: {context}

Answer:"""

    prompt = PromptTemplate(
        input_variables=["question", "context"],
        template=template
    )

    # Format the prompt
    formatted = prompt.format(
        question="What is machine learning?",
        context="We are discussing AI technologies in education."
    )

    print(formatted)

    # Alternative: Use from_template (shorter syntax)
    prompt2 = PromptTemplate.from_template(
        "Translate {text} to {language}"
    )
    print("\n" + prompt2.format(text="Hello", language="Spanish"))


# ============================================================================
# 2. ChatPromptTemplate - Multi-message chat templates
# ============================================================================

def example_chat_prompt_template():
    """ChatPromptTemplate for chat models with system/human/ai messages"""
    print("\n=== 2. ChatPromptTemplate Example ===")

    # Create a chat prompt with multiple message types
    chat_prompt = ChatPromptTemplate.from_messages([
        ("system", "You are a {role} expert. Always respond in a {tone} manner."),
        ("human", "I have a question about {topic}"),
        ("ai", "I'd be happy to help with {topic}. What specifically would you like to know?"),
        ("human", "{question}")
    ])

    # Format the messages
    messages = chat_prompt.format_messages(
        role="Python programming",
        tone="friendly and educational",
        topic="decorators",
        question="Can you explain what decorators are?"
    )

    for msg in messages:
        print(f"{msg.type}: {msg.content}\n")

    # Example with LLM
    llm = ChatOpenAI(temperature=0.7, model="gpt-3.5-turbo")

    # Create a chain
    chain = chat_prompt | llm

    result = chain.invoke({
        "role": "cooking",
        "tone": "enthusiastic",
        "topic": "pasta",
        "question": "How do I make perfect carbonara?"
    })

    print(f"AI Response: {result.content}")


# ============================================================================
# 3. StringPromptTemplate (Base Class) - Custom Implementation
# ============================================================================

class CustomPromptTemplate(StringPromptTemplate):
    """Custom prompt template that adds automatic metadata"""

    template: str

    def format(self, **kwargs) -> str:
        """Custom format method with metadata injection"""
        # Add timestamp and metadata
        from datetime import datetime

        metadata = f"[Generated at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}]\n"
        metadata += f"[User Context: {kwargs.get('user_id', 'anonymous')}]\n\n"

        # Format the template
        formatted_template = self.template.format(**kwargs)

        return metadata + formatted_template


def example_custom_string_prompt():
    """Custom StringPromptTemplate with metadata"""
    print("\n=== 3. Custom StringPromptTemplate Example ===")

    custom_prompt = CustomPromptTemplate(
        input_variables=["task", "user_id"],
        template="Task: {task}\nPlease complete this task efficiently."
    )

    result = custom_prompt.format(
        task="Analyze customer feedback",
        user_id="user_12345"
    )

    print(result)


# ============================================================================
# 4. LCEL Prompt Expression - LangChain Expression Language
# ============================================================================

def example_lcel_prompt():
    """LCEL (LangChain Expression Language) prompt chains"""
    print("\n=== 4. LCEL Prompt Expression Example ===")

    from langchain_core.output_parsers import StrOutputParser
    from langchain_core.runnables import RunnablePassthrough

    # Create prompt template
    prompt = ChatPromptTemplate.from_messages([
        ("system", "You are a helpful assistant that translates {input_language} to {output_language}."),
        ("human", "{text}")
    ])

    llm = ChatOpenAI(temperature=0, model="gpt-3.5-turbo")
    output_parser = StrOutputParser()

    # LCEL chain using pipe operator
    chain = (
        {"input_language": RunnablePassthrough(),
         "output_language": RunnablePassthrough(),
         "text": RunnablePassthrough()}
        | prompt
        | llm
        | output_parser
    )

    # Alternative: simpler chain
    simple_chain = prompt | llm | output_parser

    result = simple_chain.invoke({
        "input_language": "English",
        "output_language": "French",
        "text": "Hello, how are you?"
    })

    print(f"Translation: {result}")

    # Example: Chain with preprocessing
    preprocessing_prompt = PromptTemplate.from_template(
        "Summarize this text in {word_count} words:\n\n{text}"
    )

    summary_chain = (
        preprocessing_prompt
        | llm
        | StrOutputParser()
    )

    summary = summary_chain.invoke({
        "word_count": "10",
        "text": "Machine learning is a subset of artificial intelligence that enables computers to learn from data without being explicitly programmed. It uses algorithms to identify patterns and make predictions."
    })

    print(f"\nSummary: {summary}")


# ============================================================================
# 5. Partial Prompts - Pre-filled templates
# ============================================================================

def example_partial_prompts():
    """Partial prompts with pre-filled variables"""
    print("\n=== 5. Partial Prompts Example ===")

    # Create a prompt with some variables pre-filled
    prompt = PromptTemplate(
        template="Tell me a {adjective} joke about {content}",
        input_variables=["adjective", "content"]
    )

    # Partially fill the prompt
    partial_prompt = prompt.partial(adjective="funny")

    # Now only need to provide 'content'
    print(partial_prompt.format(content="programming"))

    # Use case: timestamp injection
    from datetime import datetime

    def get_current_time():
        return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    time_prompt = PromptTemplate(
        template="Current time: {time}\n\nUser query: {query}",
        input_variables=["query"],
        partial_variables={"time": get_current_time}
    )

    print("\n" + time_prompt.format(query="What's the weather?"))


# ============================================================================
# Main execution
# ============================================================================

if __name__ == "__main__":
    print("=" * 80)
    print("BASIC LANGCHAIN PROMPT TEMPLATES")
    print("=" * 80)

    # Run examples
    example_prompt_template()
    example_chat_prompt_template()
    example_custom_string_prompt()
    example_lcel_prompt()
    example_partial_prompts()

    print("\n" + "=" * 80)
    print("All basic prompt examples completed!")
    print("=" * 80)
