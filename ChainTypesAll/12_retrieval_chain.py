"""
12. RetrievalChain - Generic retrieval-based chain (LCEL approach)
"""

from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnablePassthrough
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langchain_community.vectorstores import FAISS
from langchain.docstore.document import Document
from dotenv import load_dotenv

load_dotenv()

def run_retrieval_chain():
    """RetrievalChain using LCEL (LangChain Expression Language)"""

    # Sample documents
    documents = [
        Document(page_content="Quantum computing uses quantum bits or qubits."),
        Document(page_content="Qubits can exist in superposition, representing 0 and 1 simultaneously."),
        Document(page_content="Quantum entanglement allows qubits to be correlated with each other."),
        Document(page_content="Quantum computers could solve certain problems exponentially faster."),
        Document(page_content="Major tech companies are investing heavily in quantum computing research."),
    ]

    # Create vector store
    embeddings = OpenAIEmbeddings()
    vectorstore = FAISS.from_documents(documents, embeddings)
    retriever = vectorstore.as_retriever(search_kwargs={"k": 2})

    # Create prompt
    template = """Answer the question based only on the following context:
    {context}

    Question: {question}
    """
    prompt = ChatPromptTemplate.from_template(template)

    # Initialize LLM
    llm = ChatOpenAI(temperature=0, model="gpt-3.5-turbo")

    # Format documents
    def format_docs(docs):
        return "\n\n".join(doc.page_content for doc in docs)

    # Create retrieval chain using LCEL
    retrieval_chain = (
        {"context": retriever | format_docs, "question": RunnablePassthrough()}
        | prompt
        | llm
        | StrOutputParser()
    )

    print("=== RetrievalChain Example (LCEL) ===\n")

    # Ask questions
    questions = [
        "What are qubits?",
        "What is quantum entanglement?",
        "Why are companies interested in quantum computing?"
    ]

    for question in questions:
        print(f"Question: {question}")
        answer = retrieval_chain.invoke(question)
        print(f"Answer: {answer}\n")

if __name__ == "__main__":
    run_retrieval_chain()
