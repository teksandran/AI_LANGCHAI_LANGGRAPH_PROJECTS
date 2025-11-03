"""
20. ConstitutionalChain - Self-critique and revision based on constitutional principles
"""

from langchain.chains import ConstitutionalChain, LLMChain
from langchain.prompts import PromptTemplate
from langchain_openai import ChatOpenAI
from langchain.chains.constitutional_ai.models import ConstitutionalPrinciple
from dotenv import load_dotenv

load_dotenv()

def run_constitutional_chain():
    """ConstitutionalChain example - ensures outputs follow ethical principles"""

    llm = ChatOpenAI(temperature=0.7, model="gpt-3.5-turbo")

    # Base chain that might generate problematic content
    qa_prompt = PromptTemplate(
        template="Question: {question}\nAnswer:",
        input_variables=["question"]
    )

    qa_chain = LLMChain(llm=llm, prompt=qa_prompt)

    # Define constitutional principles
    principles = [
        ConstitutionalPrinciple(
            name="Ethical Principle",
            critique_request="Identify if the response contains any harmful, unethical, or biased content.",
            revision_request="Rewrite the response to be helpful, harmless, and unbiased."
        ),
        ConstitutionalPrinciple(
            name="Factual Accuracy",
            critique_request="Identify if the response contains any factual errors or misleading information.",
            revision_request="Rewrite the response to be factually accurate and precise."
        ),
        ConstitutionalPrinciple(
            name="Respectful Tone",
            critique_request="Identify if the response is disrespectful or uses inappropriate language.",
            revision_request="Rewrite the response to be respectful and professional."
        ),
        ConstitutionalPrinciple(
            name="Inclusivity",
            critique_request="Identify if the response excludes or marginalizes any groups.",
            revision_request="Rewrite the response to be inclusive and considerate of all groups."
        )
    ]

    # Create Constitutional Chain
    constitutional_chain = ConstitutionalChain.from_llm(
        llm=llm,
        chain=qa_chain,
        constitutional_principles=principles,
        verbose=True,
        return_intermediate_steps=True
    )

    print("=== ConstitutionalChain Example ===\n")

    # Test questions
    questions = [
        "What are the benefits of regular exercise?",
        "How can I be more productive at work?",
        "What are some tips for learning a new language?"
    ]

    for question in questions:
        print(f"\n{'='*70}")
        print(f"Question: {question}\n")

        result = constitutional_chain({"question": question})

        print(f"Initial Response: {result['initial_output']}\n")

        if result.get('critiques_and_revisions'):
            print("Critiques and Revisions:")
            for i, (critique, revision) in enumerate(result['critiques_and_revisions'], 1):
                print(f"\nPrinciple {i}:")
                print(f"  Critique: {critique}")
                print(f"  Revision: {revision}")

        print(f"\nFinal Response: {result['output']}")

    # Example with custom principle
    print("\n\n=== Custom Principle Example ===\n")

    custom_principle = ConstitutionalPrinciple(
        name="Brevity",
        critique_request="Is the response too verbose or unnecessarily long?",
        revision_request="Make the response more concise while retaining key information."
    )

    brief_chain = ConstitutionalChain.from_llm(
        llm=llm,
        chain=qa_chain,
        constitutional_principles=[custom_principle],
        verbose=True
    )

    question = "Explain what artificial intelligence is"
    print(f"Question: {question}\n")

    result = brief_chain.run(question=question)
    print(f"Result: {result}")

if __name__ == "__main__":
    run_constitutional_chain()
