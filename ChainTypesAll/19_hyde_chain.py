"""
19. HyDE Chain (Hypothetical Document Embedder) - Generate hypothetical documents for better retrieval
"""

from langchain.chains import LLMChain, HypotheticalDocumentEmbedder
from langchain.prompts import PromptTemplate
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langchain_community.vectorstores import FAISS
from langchain.docstore.document import Document
from dotenv import load_dotenv

load_dotenv()

def run_hyde_chain():
    """HyDE Chain example - generates hypothetical documents for better retrieval"""

    # Sample knowledge base
    documents = [
        Document(page_content="Machine learning models require large amounts of training data to learn patterns effectively."),
        Document(page_content="Neural networks consist of interconnected layers of nodes that process information."),
        Document(page_content="Overfitting occurs when a model learns the training data too well and fails to generalize."),
        Document(page_content="Cross-validation is a technique to assess model performance on unseen data."),
        Document(page_content="Feature engineering involves creating new features from existing data to improve model performance."),
        Document(page_content="Regularization techniques like L1 and L2 help prevent overfitting in machine learning models."),
        Document(page_content="Gradient descent is an optimization algorithm used to minimize the loss function."),
        Document(page_content="Ensemble methods combine multiple models to improve prediction accuracy."),
    ]

    # Create base embeddings
    base_embeddings = OpenAIEmbeddings()

    # Initialize LLM
    llm = ChatOpenAI(temperature=0.7, model="gpt-3.5-turbo")

    # Create prompt for generating hypothetical documents
    prompt_template = """Please write a passage to answer the question
    Question: {question}
    Passage:"""

    prompt = PromptTemplate(input_variables=["question"], template=prompt_template)

    llm_chain = LLMChain(llm=llm, prompt=prompt)

    # Create HyDE embedder
    hyde_embeddings = HypotheticalDocumentEmbedder(
        llm_chain=llm_chain,
        base_embeddings=base_embeddings
    )

    print("=== HyDE Chain Example ===\n")

    # Create two vector stores: one with regular embeddings, one with HyDE
    print("Creating vector stores...\n")

    regular_vectorstore = FAISS.from_documents(documents, base_embeddings)
    hyde_vectorstore = FAISS.from_documents(documents, hyde_embeddings)

    # Test queries
    queries = [
        "How can I prevent my model from memorizing the training data?",
        "What techniques help improve model accuracy?",
        "How do I evaluate if my model will work well on new data?"
    ]

    for query in queries:
        print(f"\n{'='*70}")
        print(f"Query: {query}\n")

        # Regular retrieval
        print("Regular Embedding Results:")
        regular_results = regular_vectorstore.similarity_search(query, k=2)
        for i, doc in enumerate(regular_results, 1):
            print(f"{i}. {doc.page_content}")

        print("\nHyDE Embedding Results:")
        hyde_results = hyde_vectorstore.similarity_search(query, k=2)
        for i, doc in enumerate(hyde_results, 1):
            print(f"{i}. {doc.page_content}")

    print("\n" + "="*70)
    print("\nHyDE generates hypothetical documents that match the query style,")
    print("which often leads to better semantic matching in the vector space.")

if __name__ == "__main__":
    run_hyde_chain()
