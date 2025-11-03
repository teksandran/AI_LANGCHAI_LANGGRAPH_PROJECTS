"""
RAG and Contextual Prompt Templates
Demonstrates: RAGPromptTemplate, ContextualPrompt (Memory-Aware),
              OutputParser-Bound Prompts
"""

from langchain.prompts import PromptTemplate, ChatPromptTemplate
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langchain_core.output_parsers import StrOutputParser, JsonOutputParser
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
from langchain.prompts import MessagesPlaceholder
from langchain.memory import ConversationBufferMemory, ConversationSummaryMemory
from langchain.chains import LLMChain
from pydantic import BaseModel, Field
from typing import List, Dict
import os
from dotenv import load_dotenv

load_dotenv()

# ============================================================================
# 1. RAG Prompt Template - Retrieval Augmented Generation
# ============================================================================

def example_rag_prompt():
    """RAG prompt template for context-based Q&A"""
    print("\n=== 1. RAG Prompt Template Example ===")

    # Define RAG prompt template
    rag_template = """Answer the question based only on the following context:

Context:
{context}

Question: {question}

Instructions:
- Only use information from the context above
- If the answer is not in the context, say "I don't have enough information to answer that"
- Be specific and cite relevant parts of the context

Answer:"""

    rag_prompt = PromptTemplate(
        input_variables=["context", "question"],
        template=rag_template
    )

    # Simulate retrieved documents
    retrieved_context = """
Document 1: Python is a high-level, interpreted programming language created by Guido van Rossum in 1991.

Document 2: Python emphasizes code readability with significant whitespace. It supports multiple programming paradigms including procedural, object-oriented, and functional programming.

Document 3: Python's standard library is extensive, providing tools for everything from file I/O to web development.
"""

    # Format the prompt
    formatted = rag_prompt.format(
        context=retrieved_context,
        question="Who created Python and when?"
    )

    print(formatted)

    # Example with LLM
    llm = ChatOpenAI(temperature=0, model="gpt-3.5-turbo")
    chain = rag_prompt | llm | StrOutputParser()

    try:
        answer = chain.invoke({
            "context": retrieved_context,
            "question": "What programming paradigms does Python support?"
        })
        print(f"\nRAG Answer: {answer}")
    except Exception as e:
        print(f"Note: Requires OpenAI API key. Error: {e}")


# ============================================================================
# 2. Advanced RAG with Source Citation
# ============================================================================

def example_rag_with_sources():
    """RAG template that cites sources"""
    print("\n=== 2. RAG with Source Citation ===")

    rag_sources_template = """Answer the question based on the following context and cite your sources.

Context:
{context}

Question: {question}

Instructions:
- Answer the question using the context
- Cite which document(s) you used (e.g., [Doc 1], [Doc 2])
- If information is not in the context, state that clearly

Answer (with citations):"""

    rag_prompt = PromptTemplate(
        template=rag_sources_template,
        input_variables=["context", "question"]
    )

    # Structured documents
    documents = [
        {"id": "Doc 1", "content": "LangChain is a framework for developing applications powered by language models."},
        {"id": "Doc 2", "content": "LangChain provides tools for prompt management, chains, and agents."},
        {"id": "Doc 3", "content": "LangGraph is used for building stateful multi-actor applications with LLMs."}
    ]

    # Format context with source IDs
    context = "\n\n".join([f"[{doc['id']}]: {doc['content']}" for doc in documents])

    formatted = rag_prompt.format(
        context=context,
        question="What is LangGraph used for?"
    )

    print(formatted)


# ============================================================================
# 3. Contextual Prompt with Memory
# ============================================================================

def example_contextual_memory_prompt():
    """Memory-aware prompts that maintain conversation context"""
    print("\n=== 3. Contextual Prompt with Memory ===")

    # Create a prompt that uses conversation memory
    memory_prompt = ChatPromptTemplate.from_messages([
        SystemMessage(content="You are a helpful AI assistant with memory of our conversation."),
        MessagesPlaceholder(variable_name="history"),
        HumanMessage(content="{input}")
    ])

    # Initialize memory
    memory = ConversationBufferMemory(return_messages=True)

    # Simulate conversation with memory
    conversation_turns = [
        ("My name is Alice", "Nice to meet you, Alice! How can I help you today?"),
        ("I'm interested in learning Python", "Great choice! Python is a versatile language. What aspect interests you most?"),
    ]

    # Add to memory
    for human_msg, ai_msg in conversation_turns:
        memory.chat_memory.add_user_message(human_msg)
        memory.chat_memory.add_ai_message(ai_msg)

    # Format with memory
    messages = memory_prompt.format_messages(
        history=memory.chat_memory.messages,
        input="What was my name again?"
    )

    print("Conversation with memory:")
    for msg in messages:
        print(f"[{msg.type}] {msg.content}\n")


# ============================================================================
# 4. Summarizing Memory for Long Conversations
# ============================================================================

def example_summary_memory_prompt():
    """Use summary memory for long conversations"""
    print("\n=== 4. Summary Memory Prompt ===")

    llm = ChatOpenAI(temperature=0, model="gpt-3.5-turbo")

    try:
        # Create summary memory
        memory = ConversationSummaryMemory(llm=llm)

        # Add conversation history
        memory.save_context(
            {"input": "Hi, I'm working on a machine learning project"},
            {"output": "That's great! What kind of ML project are you working on?"}
        )
        memory.save_context(
            {"input": "It's a classification model for customer churn prediction"},
            {"output": "Interesting! Have you decided which algorithm to use?"}
        )
        memory.save_context(
            {"input": "I'm considering Random Forest or XGBoost"},
            {"output": "Both are excellent choices for classification. XGBoost often performs better but requires more tuning."}
        )

        # Get the summary
        summary = memory.load_memory_variables({})
        print("Conversation summary:")
        print(summary["history"])

        # Create prompt with summary
        summary_prompt = PromptTemplate(
            template="""Previous conversation summary:
{history}

Current question: {input}

Response:""",
            input_variables=["history", "input"]
        )

        formatted = summary_prompt.format(
            history=summary["history"],
            input="What were the algorithms we discussed?"
        )
        print(f"\nFormatted prompt:\n{formatted}")

    except Exception as e:
        print(f"Note: Requires OpenAI API key. Error: {e}")


# ============================================================================
# 5. Output Parser-Bound Prompt
# ============================================================================

def example_output_parser_prompt():
    """Prompts bound to specific output parsers"""
    print("\n=== 5. Output Parser-Bound Prompt ===")

    # Define output structure
    class ResearchPaper(BaseModel):
        title: str = Field(description="Title of the research paper")
        authors: List[str] = Field(description="List of author names")
        year: int = Field(description="Publication year")
        abstract: str = Field(description="Brief abstract")
        keywords: List[str] = Field(description="Key topics/keywords")

    # Create parser
    parser = JsonOutputParser(pydantic_object=ResearchPaper)

    # Create prompt with parser instructions
    prompt = PromptTemplate(
        template="""Extract research paper information from the following text.

{format_instructions}

Text: {text}

Output:""",
        input_variables=["text"],
        partial_variables={"format_instructions": parser.get_format_instructions()}
    )

    print("Format instructions from parser:")
    print(parser.get_format_instructions())

    # Example text
    paper_text = """
    Title: "Attention Is All You Need"
    Authors: Ashish Vaswani, Noam Shazeer, Niki Parmar, Jakob Uszkoreit, Llion Jones
    Year: 2017
    Abstract: The dominant sequence transduction models are based on complex recurrent or convolutional neural networks. We propose a new simple network architecture, the Transformer, based solely on attention mechanisms.
    Keywords: Transformer, Attention Mechanism, Neural Networks, NLP
    """

    formatted = prompt.format(text=paper_text)
    print(f"\nFormatted prompt:\n{formatted}")

    # With LLM
    llm = ChatOpenAI(temperature=0, model="gpt-3.5-turbo")
    chain = prompt | llm | parser

    try:
        result = chain.invoke({"text": paper_text})
        print("\nParsed output:")
        print(result)
    except Exception as e:
        print(f"Note: Requires OpenAI API key. Error: {e}")


# ============================================================================
# 6. Hybrid RAG + Memory Prompt
# ============================================================================

def example_hybrid_rag_memory():
    """Combine RAG with conversational memory"""
    print("\n=== 6. Hybrid RAG + Memory Prompt ===")

    hybrid_template = ChatPromptTemplate.from_messages([
        SystemMessage(content="""You are a helpful assistant that answers questions using both:
1. Retrieved context (knowledge base)
2. Conversation history (memory)

Prioritize retrieved context for factual questions, but use memory for personalization."""),
        MessagesPlaceholder(variable_name="chat_history", optional=True),
        HumanMessage(content="""Retrieved Context:
{context}

Question: {question}""")
    ])

    # Simulate retrieved documents
    context = """
Document: Machine learning models require training data. The quality and quantity of training data directly impacts model performance.
"""

    # Simulate chat history
    chat_history = [
        HumanMessage(content="I'm building a sentiment analysis model"),
        AIMessage(content="Great! Sentiment analysis is useful for understanding customer feedback. What dataset are you using?"),
    ]

    messages = hybrid_template.format_messages(
        chat_history=chat_history,
        context=context,
        question="How important is my training data?"
    )

    print("Hybrid RAG + Memory conversation:")
    for msg in messages:
        print(f"[{msg.type}] {msg.content}\n")


# ============================================================================
# 7. Multi-Document RAG with Ranking
# ============================================================================

def example_multi_doc_rag():
    """RAG with multiple documents and relevance ranking"""
    print("\n=== 7. Multi-Document RAG with Ranking ===")

    multi_doc_template = """You are answering questions using multiple sources. Each source has a relevance score.

Sources (ordered by relevance):
{ranked_sources}

Question: {question}

Instructions:
- Use the most relevant sources first
- Synthesize information from multiple sources when appropriate
- Mention if sources conflict
- If no sources are relevant, say so

Answer:"""

    prompt = PromptTemplate(
        template=multi_doc_template,
        input_variables=["ranked_sources", "question"]
    )

    # Simulate ranked retrieval results
    documents = [
        {"content": "Python was created by Guido van Rossum", "score": 0.95},
        {"content": "Python is widely used in data science", "score": 0.72},
        {"content": "Python supports multiple programming paradigms", "score": 0.65},
        {"content": "JavaScript is used for web development", "score": 0.23},
    ]

    # Format ranked sources
    ranked_sources = "\n".join([
        f"[Relevance: {doc['score']:.2f}] {doc['content']}"
        for doc in documents
        if doc['score'] > 0.5  # Filter by threshold
    ])

    formatted = prompt.format(
        ranked_sources=ranked_sources,
        question="Who created Python?"
    )

    print(formatted)


# ============================================================================
# Main execution
# ============================================================================

if __name__ == "__main__":
    print("=" * 80)
    print("RAG AND CONTEXTUAL PROMPT TEMPLATES")
    print("=" * 80)

    # Run examples
    example_rag_prompt()
    example_rag_with_sources()
    example_contextual_memory_prompt()
    example_summary_memory_prompt()
    example_output_parser_prompt()
    example_hybrid_rag_memory()
    example_multi_doc_rag()

    print("\n" + "=" * 80)
    print("All RAG and contextual prompt examples completed!")
    print("=" * 80)
