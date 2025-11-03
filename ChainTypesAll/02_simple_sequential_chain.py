"""
2. SimpleSequentialChain - Chains where output of one step is input to the next
"""

from langchain.chains import LLMChain, SimpleSequentialChain
from langchain.prompts import PromptTemplate
from langchain_openai import ChatOpenAI
from dotenv import load_dotenv

load_dotenv()

def run_simple_sequential_chain():
    """SimpleSequentialChain example"""

    llm = ChatOpenAI(temperature=0.7, model="gpt-3.5-turbo")

    # First chain: Generate a product name
    first_prompt = PromptTemplate(
        input_variables=["product"],
        template="What is a good name for a company that makes {product}?"
    )
    chain_one = LLMChain(llm=llm, prompt=first_prompt)

    # Second chain: Generate a slogan for the company
    second_prompt = PromptTemplate(
        input_variables=["company_name"],
        template="Write a catchy slogan for the following company: {company_name}"
    )
    chain_two = LLMChain(llm=llm, prompt=second_prompt)

    # Combine chains
    overall_chain = SimpleSequentialChain(
        chains=[chain_one, chain_two],
        verbose=True
    )

    # Run the chain
    result = overall_chain.run("eco-friendly water bottles")

    print("=== SimpleSequentialChain Example ===")
    print(f"Final Result: {result}")
    print()

    return result

if __name__ == "__main__":
    run_simple_sequential_chain()
