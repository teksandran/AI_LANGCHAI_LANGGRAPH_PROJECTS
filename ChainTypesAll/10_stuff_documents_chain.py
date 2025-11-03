"""
10. StuffDocumentsChain - Stuff all documents into a single prompt
"""

from langchain.chains.combine_documents.stuff import StuffDocumentsChain
from langchain.chains.llm import LLMChain
from langchain.prompts import PromptTemplate
from langchain_openai import ChatOpenAI
from langchain.docstore.document import Document
from dotenv import load_dotenv

load_dotenv()

def run_stuff_documents_chain():
    """StuffDocumentsChain example - combines all docs into one prompt"""

    llm = ChatOpenAI(temperature=0, model="gpt-3.5-turbo")

    # Sample documents
    documents = [
        Document(page_content="Machine learning is a subset of artificial intelligence."),
        Document(page_content="Deep learning uses neural networks with multiple layers."),
        Document(page_content="Supervised learning requires labeled training data."),
        Document(page_content="Unsupervised learning finds patterns in unlabeled data."),
    ]

    # Create prompt template
    prompt_template = """Summarize the following documents:

    {context}

    SUMMARY:"""

    prompt = PromptTemplate(template=prompt_template, input_variables=["context"])

    # Create LLM chain
    llm_chain = LLMChain(llm=llm, prompt=prompt)

    # Create StuffDocumentsChain
    stuff_chain = StuffDocumentsChain(
        llm_chain=llm_chain,
        document_variable_name="context",
        verbose=True
    )

    print("=== StuffDocumentsChain Example ===\n")

    # Run the chain
    result = stuff_chain.run(input_documents=documents)

    print(f"Summary: {result}\n")

    # Example 2: Question answering with stuffing
    print("=== Question Answering with StuffDocumentsChain ===\n")

    qa_template = """Use the following pieces of context to answer the question at the end.

    {context}

    Question: {question}
    Answer:"""

    qa_prompt = PromptTemplate(
        template=qa_template,
        input_variables=["context", "question"]
    )

    qa_llm_chain = LLMChain(llm=llm, prompt=qa_prompt)

    qa_stuff_chain = StuffDocumentsChain(
        llm_chain=qa_llm_chain,
        document_variable_name="context"
    )

    # Ask a question
    question = "What is deep learning?"
    result = qa_stuff_chain.run(
        input_documents=documents,
        question=question
    )

    print(f"Question: {question}")
    print(f"Answer: {result}")

if __name__ == "__main__":
    run_stuff_documents_chain()
