"""
22. EmbeddingChain - Custom chain for working with embeddings
"""

from langchain.chains import LLMChain
from langchain.prompts import PromptTemplate
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langchain_community.vectorstores import FAISS
from langchain.docstore.document import Document
from langchain_core.runnables import RunnableLambda, RunnablePassthrough
from langchain_core.output_parsers import StrOutputParser
from dotenv import load_dotenv
import numpy as np

load_dotenv()

def run_embedding_chain():
    """Custom embedding chain examples"""

    print("=== EmbeddingChain Example ===\n")

    # Initialize embeddings
    embeddings = OpenAIEmbeddings()

    # Example 1: Semantic similarity
    print("1. SEMANTIC SIMILARITY CHAIN:\n")

    texts = [
        "The cat sat on the mat",
        "A feline rested on a rug",
        "The dog played in the yard",
        "Python is a programming language",
        "Machine learning models learn from data"
    ]

    # Embed all texts
    text_embeddings = embeddings.embed_documents(texts)

    def find_most_similar(query_text: str, top_k: int = 2):
        """Find most similar texts to query"""
        query_embedding = embeddings.embed_query(query_text)

        # Calculate cosine similarity
        similarities = []
        for i, text_embedding in enumerate(text_embeddings):
            similarity = np.dot(query_embedding, text_embedding) / (
                np.linalg.norm(query_embedding) * np.linalg.norm(text_embedding)
            )
            similarities.append((texts[i], similarity))

        # Sort by similarity
        similarities.sort(key=lambda x: x[1], reverse=True)
        return similarities[:top_k]

    queries = [
        "A cat on a carpet",
        "Programming in Python"
    ]

    for query in queries:
        print(f"Query: {query}")
        similar = find_most_similar(query)
        for text, score in similar:
            print(f"  - {text} (similarity: {score:.4f})")
        print()

    # Example 2: Embedding-based retrieval chain
    print("\n2. EMBEDDING-BASED RETRIEVAL CHAIN:\n")

    documents = [
        Document(page_content="Apples are rich in fiber and vitamin C."),
        Document(page_content="Bananas are a good source of potassium."),
        Document(page_content="Oranges contain high amounts of vitamin C."),
        Document(page_content="Spinach is packed with iron and vitamins."),
        Document(page_content="Carrots are excellent for eye health due to beta-carotene."),
    ]

    # Create vector store
    vectorstore = FAISS.from_documents(documents, embeddings)
    retriever = vectorstore.as_retriever(search_kwargs={"k": 2})

    # Create LLM
    llm = ChatOpenAI(temperature=0, model="gpt-3.5-turbo")

    # Custom embedding chain using LCEL
    def format_docs(docs):
        return "\n".join(doc.page_content for doc in docs)

    prompt = PromptTemplate(
        template="""Use the following nutrition information to answer the question:

        {context}

        Question: {question}
        Answer:""",
        input_variables=["context", "question"]
    )

    embedding_retrieval_chain = (
        {
            "context": lambda x: format_docs(retriever.get_relevant_documents(x["question"])),
            "question": lambda x: x["question"]
        }
        | prompt
        | llm
        | StrOutputParser()
    )

    questions = [
        "Which fruits are high in vitamin C?",
        "What vegetable is good for eyes?",
        "What food has potassium?"
    ]

    for question in questions:
        print(f"Question: {question}")
        answer = embedding_retrieval_chain.invoke({"question": question})
        print(f"Answer: {answer}\n")

    # Example 3: Multi-query embedding chain
    print("\n3. MULTI-QUERY EMBEDDING CHAIN:\n")

    def generate_related_queries(original_query: str, num_queries: int = 3):
        """Generate related queries for better retrieval"""
        prompt = PromptTemplate(
            template="""Generate {num} different ways to ask the following question:

            Original question: {question}

            Provide {num} alternative phrasings, one per line:""",
            input_variables=["question", "num"]
        )

        chain = prompt | llm | StrOutputParser()
        result = chain.invoke({"question": original_query, "num": num_queries})
        queries = [q.strip() for q in result.split('\n') if q.strip()]
        return [original_query] + queries[:num_queries]

    original = "What are healthy vegetables?"
    print(f"Original query: {original}")
    related = generate_related_queries(original)
    print("\nGenerated related queries:")
    for q in related[1:]:
        print(f"  - {q}")

    # Retrieve using all queries
    all_docs = []
    for query in related:
        docs = retriever.get_relevant_documents(query)
        all_docs.extend(docs)

    # Deduplicate
    unique_docs = list({doc.page_content: doc for doc in all_docs}.values())

    print(f"\nRetrieved {len(unique_docs)} unique documents:")
    for doc in unique_docs:
        print(f"  - {doc.page_content}")

    # Example 4: Embedding distance threshold chain
    print("\n\n4. EMBEDDING DISTANCE THRESHOLD CHAIN:\n")

    def retrieve_with_threshold(query: str, threshold: float = 0.7):
        """Retrieve only documents above similarity threshold"""
        query_embedding = embeddings.embed_query(query)
        docs_with_scores = vectorstore.similarity_search_with_score(query, k=10)

        filtered_docs = [
            (doc, score) for doc, score in docs_with_scores
            if score <= threshold  # FAISS uses distance, lower is better
        ]

        return filtered_docs

    test_query = "vitamin-rich foods"
    print(f"Query: {test_query}")
    print("Documents above threshold (0.7):")

    results = retrieve_with_threshold(test_query, threshold=0.7)
    for doc, score in results:
        print(f"  - {doc.page_content} (score: {score:.4f})")

if __name__ == "__main__":
    run_embedding_chain()
