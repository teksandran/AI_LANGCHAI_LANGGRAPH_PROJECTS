"""
RAGGraph - Retrieval-Augmented Generation
Demonstrates: Document retrieval, context augmentation, grounded generation
"""

from typing import TypedDict, Literal
from langgraph.graph import StateGraph, END
import re

# Define state
class RAGState(TypedDict):
    query: str
    retrieved_documents: list[dict]
    relevant_contexts: list[str]
    augmented_prompt: str
    generated_response: str
    citations: list[str]
    confidence_score: float

# Simulated document store
DOCUMENT_STORE = [
    {
        "id": "doc1",
        "title": "Introduction to LangGraph",
        "content": "LangGraph is a library for building stateful, multi-actor applications with LLMs. It provides a graph-based abstraction for creating complex workflows.",
        "metadata": {"category": "documentation", "date": "2024-01"}
    },
    {
        "id": "doc2",
        "title": "StateGraph Basics",
        "content": "StateGraph is the core primitive in LangGraph. It allows you to define nodes and edges to create workflows. Each node is a function that processes state.",
        "metadata": {"category": "tutorial", "date": "2024-02"}
    },
    {
        "id": "doc3",
        "title": "Conditional Edges",
        "content": "Conditional edges enable dynamic routing in LangGraph. You can use functions to determine which node to execute next based on the current state.",
        "metadata": {"category": "tutorial", "date": "2024-02"}
    },
    {
        "id": "doc4",
        "title": "Human-in-the-Loop Patterns",
        "content": "Human-in-the-Loop workflows allow you to pause execution and wait for human input. This is useful for approval gates and interactive applications.",
        "metadata": {"category": "advanced", "date": "2024-03"}
    },
    {
        "id": "doc5",
        "title": "Memory and Persistence",
        "content": "LangGraph supports checkpointing and memory to maintain state across sessions. You can use checkpointers to save and restore graph state.",
        "metadata": {"category": "advanced", "date": "2024-03"}
    },
    {
        "id": "doc6",
        "title": "Python Programming Best Practices",
        "content": "Write clean, readable code. Use meaningful variable names, add docstrings, and follow PEP 8 style guidelines.",
        "metadata": {"category": "programming", "date": "2024-01"}
    }
]

# Node functions
def query_analysis_node(state: RAGState) -> RAGState:
    """Analyze and enhance the query"""
    print(f"\n🔍 QUERY ANALYSIS: Processing query...")

    query = state["query"]
    print(f"   Original query: {query}")

    # Extract key terms (simplified keyword extraction)
    # Remove common words
    stop_words = {"what", "is", "the", "a", "an", "how", "to", "can", "you", "i", "in", "for"}
    terms = [word.lower() for word in re.findall(r'\w+', query) if word.lower() not in stop_words]

    print(f"   Key terms: {', '.join(terms)}")

    return {
        **state,
        "query": query
    }

def retrieval_node(state: RAGState) -> RAGState:
    """Retrieve relevant documents"""
    print(f"\n📚 RETRIEVAL: Searching document store...")

    query = state["query"].lower()

    # Simple keyword-based retrieval (in production, use vector embeddings)
    retrieved_docs = []

    for doc in DOCUMENT_STORE:
        # Calculate relevance score based on keyword overlap
        content_lower = (doc["title"] + " " + doc["content"]).lower()
        query_terms = set(re.findall(r'\w+', query))

        # Count matching terms
        matches = sum(1 for term in query_terms if term in content_lower)

        if matches > 0:
            retrieved_docs.append({
                **doc,
                "relevance_score": matches / len(query_terms) if query_terms else 0
            })

    # Sort by relevance
    retrieved_docs.sort(key=lambda x: x["relevance_score"], reverse=True)

    # Take top 3
    top_docs = retrieved_docs[:3]

    print(f"   Retrieved {len(top_docs)} relevant documents:")
    for doc in top_docs:
        print(f"     • {doc['title']} (score: {doc['relevance_score']:.2f})")

    return {
        **state,
        "retrieved_documents": top_docs
    }

def reranking_node(state: RAGState) -> RAGState:
    """Rerank and select most relevant contexts"""
    print(f"\n🎯 RERANKING: Selecting best contexts...")

    retrieved_docs = state["retrieved_documents"]

    # Filter documents with score above threshold
    threshold = 0.3
    relevant_docs = [doc for doc in retrieved_docs if doc["relevance_score"] >= threshold]

    # Extract content chunks
    relevant_contexts = [doc["content"] for doc in relevant_docs]

    print(f"   Selected {len(relevant_contexts)} contexts for generation")

    return {
        **state,
        "relevant_contexts": relevant_contexts,
        "retrieved_documents": relevant_docs  # Keep only relevant ones
    }

def augmentation_node(state: RAGState) -> RAGState:
    """Augment prompt with retrieved context"""
    print(f"\n🔧 AUGMENTATION: Building augmented prompt...")

    query = state["query"]
    contexts = state["relevant_contexts"]

    # Build augmented prompt
    context_str = "\n\n".join([f"Context {i+1}: {ctx}" for i, ctx in enumerate(contexts)])

    augmented_prompt = f"""Answer the following question using the provided context.

Context:
{context_str}

Question: {query}

Instructions:
- Base your answer primarily on the provided context
- If the context doesn't fully answer the question, acknowledge this
- Cite which context(s) you used
"""

    print(f"   Augmented prompt created ({len(augmented_prompt)} chars)")

    return {
        **state,
        "augmented_prompt": augmented_prompt
    }

def generation_node(state: RAGState) -> RAGState:
    """Generate response using augmented context"""
    print(f"\n✍️  GENERATION: Creating response...")

    query = state["query"].lower()
    contexts = state["relevant_contexts"]
    docs = state["retrieved_documents"]

    # Simulate generation based on retrieved context
    # In production, this would use an LLM

    response_parts = []
    used_citations = []

    # Generate response based on query type
    if "what is" in query or "what are" in query:
        # Definitional query
        if contexts:
            response_parts.append(f"Based on the documentation: {contexts[0][:150]}...")
            used_citations.append(docs[0]["title"])
    elif "how" in query:
        # Procedural query
        if contexts:
            response_parts.append(f"Here's how to do it: {contexts[0][:150]}...")
            used_citations.append(docs[0]["title"])
    else:
        # General query
        if contexts:
            response_parts.append(f"According to the available information: {contexts[0][:100]}...")
            used_citations.append(docs[0]["title"])

    # Add additional context if available
    if len(contexts) > 1:
        response_parts.append(f"\n\nAdditionally, {contexts[1][:100]}...")
        used_citations.append(docs[1]["title"])

    # Combine response
    response = " ".join(response_parts)

    if not response:
        response = "I don't have enough information in my knowledge base to answer this question accurately."
        confidence = 0.0
    else:
        # Calculate confidence based on number of contexts and relevance
        avg_relevance = sum(doc["relevance_score"] for doc in docs) / len(docs) if docs else 0
        confidence = min(avg_relevance * 1.2, 1.0)  # Scale up slightly

    print(f"   Response generated (confidence: {confidence:.2f})")

    return {
        **state,
        "generated_response": response,
        "citations": used_citations,
        "confidence_score": confidence
    }

def citation_node(state: RAGState) -> RAGState:
    """Add citations to response"""
    print(f"\n📎 CITATION: Adding references...")

    response = state["generated_response"]
    citations = state["citations"]

    # Append citations
    if citations:
        citation_text = "\n\nSources:\n" + "\n".join([f"- {cite}" for cite in citations])
        final_response = response + citation_text
    else:
        final_response = response

    print(f"   Added {len(citations)} citations")

    return {
        **state,
        "generated_response": final_response
    }

# Build the graph
def create_rag_graph() -> StateGraph:
    """Create RAG graph"""
    workflow = StateGraph(RAGState)

    # Add nodes
    workflow.add_node("query_analysis", query_analysis_node)
    workflow.add_node("retrieval", retrieval_node)
    workflow.add_node("reranking", reranking_node)
    workflow.add_node("augmentation", augmentation_node)
    workflow.add_node("generation", generation_node)
    workflow.add_node("citation", citation_node)

    # Set entry point
    workflow.set_entry_point("query_analysis")

    # Add edges (linear pipeline)
    workflow.add_edge("query_analysis", "retrieval")
    workflow.add_edge("retrieval", "reranking")
    workflow.add_edge("reranking", "augmentation")
    workflow.add_edge("augmentation", "generation")
    workflow.add_edge("generation", "citation")
    workflow.add_edge("citation", END)

    return workflow.compile()

# Example usage
if __name__ == "__main__":
    print("=" * 70)
    print("RAGGraph Example - Retrieval-Augmented Generation")
    print("=" * 70)

    app = create_rag_graph()

    # Test queries
    test_queries = [
        "What is LangGraph?",
        "How do I use conditional edges?",
        "Tell me about human-in-the-loop patterns",
        "What is machine learning?",  # Not in knowledge base
    ]

    for i, query in enumerate(test_queries, 1):
        print(f"\n{'=' * 70}")
        print(f"Query {i}: {query}")
        print(f"{'=' * 70}")

        initial_state: RAGState = {
            "query": query,
            "retrieved_documents": [],
            "relevant_contexts": [],
            "augmented_prompt": "",
            "generated_response": "",
            "citations": [],
            "confidence_score": 0.0
        }

        final_state = app.invoke(initial_state)

        print(f"\n" + "─" * 70)
        print("RESPONSE:")
        print("─" * 70)
        print(final_state["generated_response"])
        print(f"\nConfidence: {final_state['confidence_score']:.2f}")
