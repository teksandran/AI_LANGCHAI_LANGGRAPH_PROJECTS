"""
9. MapReduceDocumentsChain - Process documents in parallel then combine
"""

from langchain.chains import MapReduceDocumentsChain, ReduceDocumentsChain
from langchain.chains.llm import LLMChain
from langchain.chains.combine_documents.stuff import StuffDocumentsChain
from langchain.prompts import PromptTemplate
from langchain_openai import ChatOpenAI
from langchain.docstore.document import Document
from dotenv import load_dotenv

load_dotenv()

def run_map_reduce_documents_chain():
    """MapReduceDocumentsChain example"""

    llm = ChatOpenAI(temperature=0, model="gpt-3.5-turbo")

    # Sample documents
    documents = [
        Document(page_content="The first quarter sales increased by 15% compared to last year."),
        Document(page_content="Second quarter showed a remarkable 25% growth in revenue."),
        Document(page_content="Third quarter sales remained stable with a 2% increase."),
        Document(page_content="Fourth quarter ended strong with 18% growth year-over-year."),
    ]

    # Map template - summarize each document
    map_template = """Write a concise summary of the following:
    {docs}
    CONCISE SUMMARY:"""
    map_prompt = PromptTemplate(template=map_template, input_variables=["docs"])
    map_chain = LLMChain(llm=llm, prompt=map_prompt)

    # Reduce template - combine all summaries
    reduce_template = """The following is a set of summaries:
    {docs}
    Take these and distill them into a final, consolidated summary of the main themes.
    FINAL SUMMARY:"""
    reduce_prompt = PromptTemplate(template=reduce_template, input_variables=["docs"])
    reduce_chain = LLMChain(llm=llm, prompt=reduce_prompt)

    # Combine documents chain for the reduce step
    combine_documents_chain = StuffDocumentsChain(
        llm_chain=reduce_chain,
        document_variable_name="docs"
    )

    # Reduce documents chain
    reduce_documents_chain = ReduceDocumentsChain(
        combine_documents_chain=combine_documents_chain,
        collapse_documents_chain=combine_documents_chain,
        token_max=4000,
    )

    # Map-Reduce chain
    map_reduce_chain = MapReduceDocumentsChain(
        llm_chain=map_chain,
        reduce_documents_chain=reduce_documents_chain,
        document_variable_name="docs",
        return_intermediate_steps=True,
        verbose=True
    )

    print("=== MapReduceDocumentsChain Example ===\n")

    result = map_reduce_chain({"input_documents": documents})

    print("Intermediate steps (mapped summaries):")
    for i, step in enumerate(result["intermediate_steps"], 1):
        print(f"{i}. {step}")

    print(f"\nFinal summary: {result['output_text']}")

if __name__ == "__main__":
    run_map_reduce_documents_chain()
