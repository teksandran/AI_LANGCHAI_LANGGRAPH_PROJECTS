"""
3. SequentialChain - Chains with multiple inputs/outputs between steps
"""

from langchain.chains import LLMChain, SequentialChain
from langchain.prompts import PromptTemplate
from langchain_openai import ChatOpenAI
from dotenv import load_dotenv

load_dotenv()

def run_sequential_chain():
    """SequentialChain example with multiple inputs and outputs"""

    llm = ChatOpenAI(temperature=0.7, model="gpt-3.5-turbo")

    # Chain 1: Generate synopsis
    synopsis_template = """You are a playwright. Given the title and era of a play,
    generate a synopsis for that play.

    Title: {title}
    Era: {era}
    Playwright: This is a synopsis of the above play:"""

    synopsis_prompt = PromptTemplate(
        input_variables=["title", "era"],
        template=synopsis_template
    )
    synopsis_chain = LLMChain(
        llm=llm,
        prompt=synopsis_prompt,
        output_key="synopsis"
    )

    # Chain 2: Generate review
    review_template = """You are a play critic. Given the synopsis of a play,
    write a review for that play.

    Play Synopsis: {synopsis}
    Review from a critic of the above play:"""

    review_prompt = PromptTemplate(
        input_variables=["synopsis"],
        template=review_template
    )
    review_chain = LLMChain(
        llm=llm,
        prompt=review_prompt,
        output_key="review"
    )

    # Combine chains
    overall_chain = SequentialChain(
        chains=[synopsis_chain, review_chain],
        input_variables=["title", "era"],
        output_variables=["synopsis", "review"],
        verbose=True
    )

    # Run the chain
    result = overall_chain({
        "title": "The Future of AI",
        "era": "2050"
    })

    print("=== SequentialChain Example ===")
    print(f"Synopsis: {result['synopsis']}\n")
    print(f"Review: {result['review']}")
    print()

    return result

if __name__ == "__main__":
    run_sequential_chain()
