"""
13. SummarizationChain - Summarize documents
"""

from langchain.chains.summarize import load_summarize_chain
from langchain_openai import ChatOpenAI
from langchain.docstore.document import Document
from langchain.prompts import PromptTemplate
from dotenv import load_dotenv

load_dotenv()

def run_summarization_chain():
    """SummarizationChain examples with different methods"""

    llm = ChatOpenAI(temperature=0, model="gpt-3.5-turbo")

    # Long document
    long_text = """
    The history of artificial intelligence began in antiquity, with myths, stories and rumors
    of artificial beings endowed with intelligence or consciousness by master craftsmen.
    The seeds of modern AI were planted by classical philosophers who attempted to describe
    human thinking as a symbolic system.

    The field of AI research was founded at a workshop at Dartmouth College in 1956, where
    the term "artificial intelligence" was coined. The first decades were marked by optimism
    and significant funding, leading to early successes in problem-solving and symbolic methods.

    However, progress was slower than expected, leading to the "AI winter" of the 1970s-1980s,
    when funding and interest decreased. The field was revitalized in the 1990s and 2000s by
    new approaches, including machine learning and neural networks.

    The 2010s saw breakthroughs in deep learning, particularly in computer vision and natural
    language processing. Large language models, starting with GPT-2 in 2019, demonstrated
    unprecedented language understanding and generation capabilities.

    Today, AI is integrated into many aspects of daily life, from smartphone assistants to
    recommendation systems. Research continues into areas like reinforcement learning,
    explainable AI, and artificial general intelligence.
    """

    documents = [Document(page_content=long_text)]

    print("=== SummarizationChain Examples ===\n")

    # Method 1: Stuff - puts all docs into one prompt
    print("1. STUFF METHOD:")
    stuff_chain = load_summarize_chain(llm, chain_type="stuff", verbose=True)
    stuff_summary = stuff_chain.run(documents)
    print(f"Summary: {stuff_summary}\n")

    # Method 2: Map-Reduce - summarizes each doc then combines
    print("\n2. MAP-REDUCE METHOD:")
    map_reduce_chain = load_summarize_chain(llm, chain_type="map_reduce", verbose=True)
    map_reduce_summary = map_reduce_chain.run(documents)
    print(f"Summary: {map_reduce_summary}\n")

    # Method 3: Refine - iteratively refines summary
    print("\n3. REFINE METHOD:")
    refine_chain = load_summarize_chain(llm, chain_type="refine", verbose=True)
    refine_summary = refine_chain.run(documents)
    print(f"Summary: {refine_summary}\n")

    # Method 4: Custom prompt
    print("\n4. CUSTOM PROMPT:")
    custom_prompt = PromptTemplate(
        template="Write a bullet-point summary of the following:\n\n{text}\n\nBULLET POINTS:",
        input_variables=["text"]
    )
    custom_chain = load_summarize_chain(
        llm,
        chain_type="stuff",
        prompt=custom_prompt
    )
    custom_summary = custom_chain.run(documents)
    print(f"Summary: {custom_summary}")

if __name__ == "__main__":
    run_summarization_chain()
