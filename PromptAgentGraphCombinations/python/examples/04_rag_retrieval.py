"""
Example 4: RAGPromptTemplate + RetrievalAgent + RAGGraph

Purpose: Grounded retrieval-augmented generation for factual responses
Use Case: Document QA, internal knowledge bases, enterprise data

Run: python examples/04_rag_retrieval.py
"""

from typing import TypedDict, List
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.documents import Document
from langchain_community.vectorstores import FAISS
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langgraph.graph import StateGraph, END
from dotenv import load_dotenv

load_dotenv()

# ===== PROMPTS =====
RAG_SYSTEM_PROMPT = """You are a helpful AI assistant that answers questions based on provided context.

IMPORTANT RULES:
1. Only use information from the provided context
2. If context doesn't contain enough information, say so clearly
3. Cite the source document when providing information
4. Be specific and accurate"""

RAG_QUERY_PROMPT = """Context from knowledge base:

{context}

---

Question: {question}

Answer based on the context above. Include source citations.

Answer:"""

# ===== SAMPLE DOCUMENTS =====
SAMPLE_DOCUMENTS = [
    {
        "content": """LangChain is a framework for developing applications powered by language models.
        It provides modular components for working with LLMs, including prompt templates, chains, and agents.
        LangChain supports multiple LLM providers like OpenAI, Anthropic, and others.""",
        "metadata": {"source": "langchain_overview.txt", "category": "framework"}
    },
    {
        "content": """LangGraph is a library for building stateful, multi-actor applications with LLMs.
        It extends LangChain with graph-based orchestration capabilities. LangGraph allows you to define
        complex workflows as graphs with nodes and edges.""",
        "metadata": {"source": "langgraph_intro.txt", "category": "framework"}
    },
    {
        "content": """Retrieval-Augmented Generation (RAG) combines information retrieval with text generation.
        RAG systems first retrieve relevant documents from a knowledge base, then use those documents
        as context for generating responses. This reduces hallucinations.""",
        "metadata": {"source": "rag_explanation.txt", "category": "technique"}
    },
    {
        "content": """Vector databases store embeddings - numerical representations of text.
        These databases enable semantic search, where queries return results based on meaning
        rather than exact keyword matches.""",
        "metadata": {"source": "vector_db_guide.txt", "category": "infrastructure"}
    }
]

# ===== STATE =====
class RAGState(TypedDict):
    question: str
    retrieved_documents: List[Document]
    context: str
    answer: str
    sources: List[str]
    retrieval_attempts: int
    max_retrieval_attempts: int

# ===== VECTOR STORE =====
def create_vector_store() -> FAISS:
    print("📚 Initializing vector store...")
    embeddings = OpenAIEmbeddings(model="text-embedding-3-small")

    documents = [
        Document(page_content=doc["content"], metadata=doc["metadata"])
        for doc in SAMPLE_DOCUMENTS
    ]

    splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50)
    split_docs = splitter.split_documents(documents)

    print(f"   📄 Loaded {len(SAMPLE_DOCUMENTS)} documents")
    print(f"   ✂️ Split into {len(split_docs)} chunks")

    vectorstore = FAISS.from_documents(split_docs, embeddings)
    print("   ✅ Vector store ready\n")

    return vectorstore

# ===== NODES =====
def retrieval_node(state: RAGState, vectorstore: FAISS) -> RAGState:
    print(f"\n🔍 RETRIEVAL NODE - Attempt {state['retrieval_attempts'] + 1}")
    print(f"   Query: \"{state['question']}\"")

    results = vectorstore.similarity_search(state["question"], k=3)
    print(f"   📄 Retrieved {len(results)} documents")

    for i, doc in enumerate(results, 1):
        print(f"      {i}. {doc.metadata['source']}")

    return {
        **state,
        "retrieved_documents": results,
        "retrieval_attempts": state["retrieval_attempts"] + 1
    }

def generation_node(state: RAGState) -> RAGState:
    print("\n✍️ GENERATION NODE - Creating answer")
    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.3)

    context = "\n\n---\n\n".join([
        f"[Source: {doc.metadata['source']}]\n{doc.page_content}"
        for doc in state["retrieved_documents"]
    ])

    messages = [
        ("system", RAG_SYSTEM_PROMPT),
        ("human", RAG_QUERY_PROMPT)
    ]
    prompt = ChatPromptTemplate.from_messages(messages)

    response = llm.invoke(prompt.format_messages(context=context, question=state["question"]))
    sources = list(set([doc.metadata["source"] for doc in state["retrieved_documents"]]))

    print(f"   ✅ Generated answer with {len(sources)} sources")

    return {
        **state,
        "context": context,
        "answer": response.content,
        "sources": sources
    }

# ===== GRAPH =====
def create_rag_graph(vectorstore: FAISS) -> StateGraph:
    workflow = StateGraph(RAGState)

    workflow.add_node("retrieval", lambda s: retrieval_node(s, vectorstore))
    workflow.add_node("generation", generation_node)

    workflow.set_entry_point("retrieval")
    workflow.add_edge("retrieval", "generation")
    workflow.add_edge("generation", END)

    return workflow.compile()

# ===== MAIN =====
def main():
    print("=" * 80)
    print("🚀 RAG (Retrieval-Augmented Generation) Example")
    print("=" * 80)

    vectorstore = create_vector_store()
    graph = create_rag_graph(vectorstore)

    questions = [
        "What is LangGraph and how does it relate to LangChain?",
        "Explain how RAG systems work",
        "What are vector databases used for?"
    ]

    for question in questions:
        print(f"\n❓ Question: {question}")

        result = graph.invoke({
            "question": question,
            "retrieved_documents": [],
            "context": "",
            "answer": "",
            "sources": [],
            "retrieval_attempts": 0,
            "max_retrieval_attempts": 2
        })

        print(f"\n💡 ANSWER:\n{result['answer']}")
        print(f"\n📚 Sources: {', '.join(result['sources'])}\n")

if __name__ == "__main__":
    main()
