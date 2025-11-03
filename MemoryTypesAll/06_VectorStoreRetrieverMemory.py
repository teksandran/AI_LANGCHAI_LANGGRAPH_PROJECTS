"""
VectorStoreRetrieverMemory - Uses vector store for semantic search
Retrieves relevant past conversations based on semantic similarity
"""

from langchain.memory import VectorStoreRetrieverMemory
from langchain.chains import ConversationChain
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langchain.vectorstores import FAISS
from langchain.schema import Document
import os
from dotenv import load_dotenv

load_dotenv()

def demo_vector_store_retriever_memory():
    """
    VectorStoreRetrieverMemory uses semantic search to retrieve relevant memories.
    Best for: Long conversations, finding related past discussions, semantic context
    Limitations: Requires vector store setup, embedding costs, not chronological
    """

    print("=" * 60)
    print("SETTING UP VECTOR STORE MEMORY")
    print("=" * 60)

    # Create embeddings and vector store
    embeddings = OpenAIEmbeddings()

    # Initialize with empty FAISS vector store
    vectorstore = FAISS.from_texts(
        ["Initial setup"],
        embedding=embeddings,
        metadatas=[{"source": "init"}]
    )

    # Create retriever
    retriever = vectorstore.as_retriever(search_kwargs={"k": 2})

    # Create vector store memory
    memory = VectorStoreRetrieverMemory(retriever=retriever)

    print("✓ Vector store initialized")
    print("✓ Memory created with semantic search capability")

    print("\n" + "=" * 60)
    print("ADDING CONVERSATION HISTORY")
    print("=" * 60)

    # Add various conversations on different topics
    conversations = [
        {
            "input": "I love programming in Python for data science projects.",
            "output": "That's great! Python has excellent libraries like pandas, numpy, and scikit-learn for data science."
        },
        {
            "input": "I'm interested in machine learning algorithms.",
            "output": "Machine learning includes supervised learning, unsupervised learning, and reinforcement learning approaches."
        },
        {
            "input": "Tell me about web development with JavaScript.",
            "output": "JavaScript is essential for web development, with frameworks like React, Vue, and Angular being very popular."
        },
        {
            "input": "I need to learn about database design.",
            "output": "Database design involves normalization, indexing, and choosing between SQL and NoSQL based on your needs."
        },
        {
            "input": "What are the best practices for API development?",
            "output": "REST API best practices include proper HTTP methods, status codes, versioning, and comprehensive documentation."
        },
        {
            "input": "I want to build a neural network.",
            "output": "Neural networks can be built using TensorFlow or PyTorch. Start with simple architectures like feedforward networks."
        },
    ]

    for i, conv in enumerate(conversations, 1):
        memory.save_context(
            {"input": conv["input"]},
            {"output": conv["output"]}
        )
        print(f"✓ Saved conversation {i}: {conv['input'][:50]}...")

    print("\n" + "=" * 60)
    print("SEMANTIC RETRIEVAL EXAMPLES")
    print("=" * 60)

    # Test semantic retrieval
    test_queries = [
        "What do you know about Python?",
        "Tell me about deep learning",
        "I need info on web development",
    ]

    for query in test_queries:
        print(f"\n🔍 Query: {query}")
        relevant_memories = memory.load_memory_variables({"prompt": query})
        print(f"📚 Retrieved relevant context:")
        print(relevant_memories["history"])
        print("-" * 60)

    print("\n" + "=" * 60)
    print("INTEGRATED WITH CONVERSATION CHAIN")
    print("=" * 60)

    # Create new memory for conversation
    llm = ChatOpenAI(temperature=0.7, model="gpt-3.5-turbo")

    # Setup vector store for conversation
    conv_vectorstore = FAISS.from_texts(
        ["Conversation starting"],
        embedding=embeddings,
    )

    conv_memory = VectorStoreRetrieverMemory(
        retriever=conv_vectorstore.as_retriever(search_kwargs={"k": 3})
    )

    # Pre-populate with some context
    background_info = [
        {
            "input": "My name is Alice and I work as a data scientist at TechCorp.",
            "output": "Nice to meet you Alice! Data science at TechCorp sounds exciting."
        },
        {
            "input": "I'm working on customer segmentation using clustering algorithms.",
            "output": "Clustering is great for segmentation. K-means and DBSCAN are popular choices."
        },
        {
            "input": "We have about 500,000 customer records to analyze.",
            "output": "That's a substantial dataset. You'll want to ensure your algorithms can scale efficiently."
        },
    ]

    for info in background_info:
        conv_memory.save_context({"input": info["input"]}, {"output": info["output"]})

    # Create conversation chain
    conversation = ConversationChain(
        llm=llm,
        memory=conv_memory,
        verbose=True
    )

    # Ask questions that should retrieve relevant context
    questions = [
        "What's my name?",  # Should retrieve name info
        "What project am I working on?",  # Should retrieve project info
        "How much data do we have?",  # Should retrieve data size info
    ]

    for question in questions:
        print(f"\n{'='*60}")
        response = conversation.predict(input=question)
        print(f"User: {question}")
        print(f"Bot: {response}")

    print("\n" + "=" * 60)
    print("ADVANCED: CUSTOM RETRIEVER PARAMETERS")
    print("=" * 60)

    # Create memory with different retrieval parameters
    advanced_vectorstore = FAISS.from_texts(
        ["Setup"],
        embedding=embeddings,
    )

    # Retrieve more results
    advanced_memory = VectorStoreRetrieverMemory(
        retriever=advanced_vectorstore.as_retriever(
            search_kwargs={
                "k": 5,  # Retrieve top 5 most relevant
            }
        )
    )

    # Add technical documentation-style entries
    tech_docs = [
        {"input": "How do I install the package?", "output": "Use pip install package-name"},
        {"input": "How to configure logging?", "output": "Set up logging with logging.basicConfig()"},
        {"input": "How to connect to database?", "output": "Use connection strings with SQLAlchemy"},
        {"input": "How to deploy the application?", "output": "Use Docker containers and Kubernetes"},
        {"input": "How to run tests?", "output": "Execute pytest in the terminal"},
        {"input": "How to optimize performance?", "output": "Profile code and use caching strategies"},
    ]

    for doc in tech_docs:
        advanced_memory.save_context({"input": doc["input"]}, {"output": doc["output"]})

    # Query with semantic search
    print("\n🔍 Query: Tell me about deployment and testing")
    result = advanced_memory.load_memory_variables({"prompt": "deployment and testing procedures"})
    print("📚 Retrieved (top 5 most relevant):")
    print(result["history"])

    print("\n" + "=" * 60)
    print("MEMORY STATISTICS")
    print("=" * 60)
    print(f"Vector store size: {conv_vectorstore.index.ntotal} documents")
    print(f"Embedding dimensions: {len(embeddings.embed_query('test'))}")

if __name__ == "__main__":
    print("\n" + "🔍 VectorStoreRetrieverMemory Demo 🔍".center(60))
    print("=" * 60)
    demo_vector_store_retriever_memory()
    print("\n✅ Demo completed successfully!")
