"""
6. RetrievalQAChain - Question answering over documents using retrieval
"""

from langchain.chains import RetrievalQA
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langchain.text_splitter import CharacterTextSplitter
from langchain_community.vectorstores import FAISS
from langchain.docstore.document import Document
from dotenv import load_dotenv

load_dotenv()

def run_retrieval_qa_chain():
    """RetrievalQAChain example for question answering over documents"""

    # Sample documents
    documents = [
        Document(page_content="LangChain is a framework for developing applications powered by language models.",
                 metadata={"source": "doc1"}),
        Document(page_content="It enables applications that are context-aware and can reason about information.",
                 metadata={"source": "doc2"}),
        Document(page_content="LangChain provides modules for prompts, models, indexes, memory, and chains.",
                 metadata={"source": "doc3"}),
        Document(page_content="You can use LangChain to build chatbots, question-answering systems, and agents.",
                 metadata={"source": "doc4"}),
        Document(page_content="Vector stores in LangChain allow you to store and retrieve embeddings efficiently.",
                 metadata={"source": "doc5"}),
    ]

    # Split documents (in this case they're already small)
    text_splitter = CharacterTextSplitter(chunk_size=1000, chunk_overlap=0)
    texts = text_splitter.split_documents(documents)

    # Create embeddings and vector store
    embeddings = OpenAIEmbeddings()
    vectorstore = FAISS.from_documents(texts, embeddings)

    # Create retriever
    retriever = vectorstore.as_retriever(search_kwargs={"k": 2})

    # Initialize LLM
    llm = ChatOpenAI(temperature=0, model="gpt-3.5-turbo")

    # Create RetrievalQA chain
    qa_chain = RetrievalQA.from_chain_type(
        llm=llm,
        chain_type="stuff",  # Can be "stuff", "map_reduce", "refine", or "map_rerank"
        retriever=retriever,
        return_source_documents=True,
        verbose=True
    )

    print("=== RetrievalQAChain Example ===")

    # Ask questions
    questions = [
        "What is LangChain?",
        "What can I build with LangChain?",
        "What modules does LangChain provide?"
    ]

    for question in questions:
        print(f"\nQuestion: {question}")
        result = qa_chain({"query": question})
        print(f"Answer: {result['result']}")
        print(f"Source documents: {[doc.metadata['source'] for doc in result['source_documents']]}")

if __name__ == "__main__":
    run_retrieval_qa_chain()
