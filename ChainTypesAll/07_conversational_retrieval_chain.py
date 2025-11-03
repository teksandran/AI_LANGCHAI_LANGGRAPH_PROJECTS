"""
7. ConversationalRetrievalChain - QA with conversation history
"""

from langchain.chains import ConversationalRetrievalChain
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langchain.text_splitter import CharacterTextSplitter
from langchain_community.vectorstores import FAISS
from langchain.docstore.document import Document
from langchain.memory import ConversationBufferMemory
from dotenv import load_dotenv

load_dotenv()

def run_conversational_retrieval_chain():
    """ConversationalRetrievalChain example with chat history"""

    # Sample documents about Python
    documents = [
        Document(page_content="Python is a high-level, interpreted programming language known for its simplicity.",
                 metadata={"source": "python_intro"}),
        Document(page_content="Python supports multiple programming paradigms including procedural, object-oriented, and functional programming.",
                 metadata={"source": "python_paradigms"}),
        Document(page_content="Popular Python frameworks include Django for web development, NumPy for numerical computing, and TensorFlow for machine learning.",
                 metadata={"source": "python_frameworks"}),
        Document(page_content="Python uses indentation to define code blocks instead of curly braces.",
                 metadata={"source": "python_syntax"}),
        Document(page_content="Python's standard library is extensive and includes modules for file I/O, networking, and more.",
                 metadata={"source": "python_stdlib"}),
    ]

    # Create vector store
    text_splitter = CharacterTextSplitter(chunk_size=1000, chunk_overlap=0)
    texts = text_splitter.split_documents(documents)
    embeddings = OpenAIEmbeddings()
    vectorstore = FAISS.from_documents(texts, embeddings)

    # Initialize LLM
    llm = ChatOpenAI(temperature=0, model="gpt-3.5-turbo")

    # Create memory
    memory = ConversationBufferMemory(
        memory_key="chat_history",
        return_messages=True,
        output_key="answer"
    )

    # Create ConversationalRetrievalChain
    qa_chain = ConversationalRetrievalChain.from_llm(
        llm=llm,
        retriever=vectorstore.as_retriever(),
        memory=memory,
        return_source_documents=True,
        verbose=True
    )

    print("=== ConversationalRetrievalChain Example ===")

    # Have a conversation
    conversation = [
        "What is Python?",
        "What programming paradigms does it support?",
        "Can you give me examples of frameworks?",
        "What did you tell me about syntax earlier?"
    ]

    for question in conversation:
        print(f"\nUser: {question}")
        result = qa_chain({"question": question})
        print(f"Assistant: {result['answer']}")

if __name__ == "__main__":
    run_conversational_retrieval_chain()
