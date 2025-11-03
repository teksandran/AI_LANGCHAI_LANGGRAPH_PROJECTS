"""
11. RefineDocumentsChain - Iteratively refine output by processing docs sequentially
"""

from langchain.chains import RefineDocumentsChain, LLMChain
from langchain.prompts import PromptTemplate
from langchain_openai import ChatOpenAI
from langchain.docstore.document import Document
from dotenv import load_dotenv

load_dotenv()

def run_refine_documents_chain():
    """RefineDocumentsChain example - iteratively refines the answer"""

    llm = ChatOpenAI(temperature=0, model="gpt-3.5-turbo")

    # Sample documents about climate change
    documents = [
        Document(page_content="Global temperatures have risen by approximately 1.1°C since pre-industrial times."),
        Document(page_content="The main cause of climate change is greenhouse gas emissions from human activities."),
        Document(page_content="Rising sea levels threaten coastal communities around the world."),
        Document(page_content="Renewable energy sources like solar and wind can help reduce carbon emissions."),
        Document(page_content="Climate change impacts include extreme weather events, droughts, and biodiversity loss."),
    ]

    # Initial prompt - for the first document
    initial_prompt_template = """Write a summary of the following:
    {context}

    SUMMARY:"""
    initial_prompt = PromptTemplate(
        template=initial_prompt_template,
        input_variables=["context"]
    )
    initial_llm_chain = LLMChain(llm=llm, prompt=initial_prompt)

    # Refine prompt - for subsequent documents
    refine_prompt_template = """Here's your current summary:
    {existing_answer}

    We have the opportunity to refine the summary with more context below:
    {context}

    Given the new context, refine the original summary.
    If the context isn't useful, return the original summary.
    REFINED SUMMARY:"""
    refine_prompt = PromptTemplate(
        template=refine_prompt_template,
        input_variables=["existing_answer", "context"]
    )
    refine_llm_chain = LLMChain(llm=llm, prompt=refine_prompt)

    # Create RefineDocumentsChain
    refine_chain = RefineDocumentsChain(
        initial_llm_chain=initial_llm_chain,
        refine_llm_chain=refine_llm_chain,
        document_variable_name="context",
        initial_response_name="existing_answer",
        verbose=True,
        return_intermediate_steps=True
    )

    print("=== RefineDocumentsChain Example ===\n")

    # Run the chain
    result = refine_chain({"input_documents": documents})

    print("\nIntermediate steps:")
    for i, step in enumerate(result["intermediate_steps"], 1):
        print(f"\nStep {i}: {step}")

    print(f"\n{'='*60}")
    print(f"Final refined summary:\n{result['output_text']}")

if __name__ == "__main__":
    run_refine_documents_chain()
