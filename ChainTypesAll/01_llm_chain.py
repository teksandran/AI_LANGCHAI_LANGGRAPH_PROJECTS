"""
1. LLMChain - The most basic chain that calls an LLM with a prompt
"""

from langchain.chains import LLMChain
from langchain.prompts import PromptTemplate
from langchain_openai import ChatOpenAI
from dotenv import load_dotenv

load_dotenv()

def run_llm_chain():
    """Basic LLMChain example"""

    # Initialize LLM
    llm = ChatOpenAI(temperature=0.7, model="gpt-3.5-turbo")

    # Create a prompt template
    prompt = PromptTemplate(
        input_variables=["product"],
        template="What is a good name for a company that makes {product}?"
    )

    # Create the chain
    chain = LLMChain(llm=llm, prompt=prompt)

    # Run the chain
    result = chain.run(product="eco-friendly water bottles")

    print("=== LLMChain Example ===")
    print(f"Result: {result}")
    print()

    return result

if __name__ == "__main__":
    run_llm_chain()
