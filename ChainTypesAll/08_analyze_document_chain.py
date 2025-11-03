"""
8. AnalyzeDocumentChain - Analyze a single long document
"""

from langchain.chains import AnalyzeDocumentChain
from langchain.chains.summarize import load_summarize_chain
from langchain.chains.question_answering import load_qa_chain
from langchain_openai import ChatOpenAI
from dotenv import load_dotenv

load_dotenv()

def run_analyze_document_chain():
    """AnalyzeDocumentChain example for analyzing a single document"""

    llm = ChatOpenAI(temperature=0, model="gpt-3.5-turbo")

    # Long document to analyze
    document = """
    Artificial Intelligence (AI) has revolutionized numerous industries in recent years.
    Machine learning, a subset of AI, enables computers to learn from data without being
    explicitly programmed. Deep learning, a further subset of machine learning, uses neural
    networks with multiple layers to process complex patterns.

    Natural Language Processing (NLP) is a branch of AI that helps computers understand,
    interpret, and generate human language. It powers applications like chatbots, translation
    services, and sentiment analysis tools.

    Computer vision, another important AI field, enables machines to interpret and understand
    visual information from the world. It's used in facial recognition, autonomous vehicles,
    and medical imaging.

    The ethical implications of AI are significant. Issues like bias in algorithms, privacy
    concerns, and job displacement need careful consideration. As AI continues to advance,
    establishing ethical guidelines and regulations becomes increasingly important.

    The future of AI holds immense potential. From personalized medicine to climate change
    solutions, AI could help address some of humanity's greatest challenges. However,
    responsible development and deployment are crucial to ensure AI benefits all of society.
    """

    print("=== AnalyzeDocumentChain Example ===\n")

    # Example 1: Summarization
    print("1. Summarizing the document:")
    summarize_chain = load_summarize_chain(llm, chain_type="map_reduce")
    summarize_document_chain = AnalyzeDocumentChain(
        combine_docs_chain=summarize_chain
    )
    summary = summarize_document_chain.run(document)
    print(f"Summary: {summary}\n")

    # Example 2: Question Answering
    print("2. Answering questions about the document:")
    qa_chain = load_qa_chain(llm, chain_type="stuff")
    qa_document_chain = AnalyzeDocumentChain(combine_docs_chain=qa_chain)

    questions = [
        "What is Natural Language Processing?",
        "What are some ethical implications of AI?",
        "What fields does the document mention?"
    ]

    for question in questions:
        answer = qa_document_chain.run(
            input_document=document,
            question=question
        )
        print(f"Q: {question}")
        print(f"A: {answer}\n")

if __name__ == "__main__":
    run_analyze_document_chain()
