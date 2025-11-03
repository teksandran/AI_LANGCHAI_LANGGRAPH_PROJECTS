"""
Zero-Shot and Few-Shot Prompting Examples
==========================================
Demonstrates basic prompting techniques with LangChain.

Zero-shot: Prompting without examples
Few-shot: Prompting with examples to guide the model
"""

from langchain_openai import ChatOpenAI
from langchain_core.prompts import PromptTemplate, FewShotPromptTemplate
from langchain_core.output_parsers import StrOutputParser
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


def zero_shot_example():
    """
    Zero-shot prompting: Ask the model to perform a task without examples.
    The model relies entirely on its pre-training.
    """
    print("\n" + "="*60)
    print("ZERO-SHOT PROMPTING")
    print("="*60 + "\n")

    # Initialize the LLM
    llm = ChatOpenAI(
        model="gpt-3.5-turbo",
        temperature=0.7
    )

    # Create a simple prompt template
    prompt = PromptTemplate(
        input_variables=["task", "input_text"],
        template="""Task: {task}

Input: {input_text}

Output:"""
    )

    # Create the chain
    chain = prompt | llm | StrOutputParser()

    # Example 1: Sentiment Analysis
    result1 = chain.invoke({
        "task": "Classify the sentiment of the following text as Positive, Negative, or Neutral.",
        "input_text": "I absolutely loved this product! It exceeded all my expectations."
    })
    print("Example 1 - Sentiment Analysis:")
    print(f"Result: {result1}\n")

    # Example 2: Language Translation
    result2 = chain.invoke({
        "task": "Translate the following English text to French.",
        "input_text": "Hello, how are you today?"
    })
    print("Example 2 - Translation:")
    print(f"Result: {result2}\n")

    # Example 3: Text Summarization
    result3 = chain.invoke({
        "task": "Summarize the following text in one sentence.",
        "input_text": "Artificial intelligence has revolutionized many industries. From healthcare to finance, AI systems are now capable of performing complex tasks that once required human intelligence. Machine learning algorithms can analyze vast amounts of data and identify patterns that humans might miss."
    })
    print("Example 3 - Summarization:")
    print(f"Result: {result3}\n")


def few_shot_example():
    """
    Few-shot prompting: Provide examples to guide the model's behavior.
    This helps the model understand the desired output format and style.
    """
    print("\n" + "="*60)
    print("FEW-SHOT PROMPTING")
    print("="*60 + "\n")

    # Initialize the LLM
    llm = ChatOpenAI(
        model="gpt-3.5-turbo",
        temperature=0.3
    )

    # Example 1: Sentiment Classification with Examples
    print("Example 1 - Sentiment Classification with Few-Shot:")

    # Define examples
    examples = [
        {
            "text": "This movie was absolutely fantastic! I loved every minute.",
            "sentiment": "Positive"
        },
        {
            "text": "The service was terrible and the food was cold.",
            "sentiment": "Negative"
        },
        {
            "text": "The weather is cloudy today.",
            "sentiment": "Neutral"
        }
    ]

    # Create example template
    example_template = """
Text: {text}
Sentiment: {sentiment}"""

    example_prompt = PromptTemplate(
        input_variables=["text", "sentiment"],
        template=example_template
    )

    # Create few-shot prompt
    few_shot_prompt = FewShotPromptTemplate(
        examples=examples,
        example_prompt=example_prompt,
        prefix="Classify the sentiment of the following texts as Positive, Negative, or Neutral.\n\nExamples:",
        suffix="\nText: {input}\nSentiment:",
        input_variables=["input"]
    )

    # Create chain
    chain = few_shot_prompt | llm | StrOutputParser()

    # Test with new inputs
    test_inputs = [
        "I'm not sure how I feel about this product.",
        "Best purchase I've ever made! Highly recommend!",
        "The package arrived on time."
    ]

    for test_input in test_inputs:
        result = chain.invoke({"input": test_input})
        print(f"Input: {test_input}")
        print(f"Sentiment: {result}\n")

    # Example 2: Custom Format Extraction
    print("\nExample 2 - Product Review Parsing:")

    review_examples = [
        {
            "review": "Great phone! Battery lasts 2 days. Screen is beautiful. Price: $699",
            "output": "Product: Phone\nPros: Long battery life, beautiful screen\nPrice: $699"
        },
        {
            "review": "Laptop is fast but gets hot. Good for coding. Costs $1200",
            "output": "Product: Laptop\nPros: Fast, good for coding\nCons: Gets hot\nPrice: $1200"
        }
    ]

    review_example_template = """
Review: {review}
Parsed Output:
{output}"""

    review_example_prompt = PromptTemplate(
        input_variables=["review", "output"],
        template=review_example_template
    )

    review_few_shot_prompt = FewShotPromptTemplate(
        examples=review_examples,
        example_prompt=review_example_prompt,
        prefix="Parse product reviews into a structured format.\n\nExamples:",
        suffix="\nReview: {input}\nParsed Output:",
        input_variables=["input"]
    )

    review_chain = review_few_shot_prompt | llm | StrOutputParser()

    test_review = "Amazing headphones! Crystal clear sound. A bit pricey at $350 but worth it."
    result = review_chain.invoke({"input": test_review})
    print(f"Input Review: {test_review}")
    print(f"Parsed Output:\n{result}\n")


def dynamic_few_shot_example():
    """
    Dynamic Few-Shot: Select relevant examples based on input similarity.
    Useful when you have many examples and want to show only the most relevant ones.
    """
    print("\n" + "="*60)
    print("DYNAMIC FEW-SHOT PROMPTING")
    print("="*60 + "\n")

    from langchain_core.example_selectors import SemanticSimilarityExampleSelector
    from langchain_openai import OpenAIEmbeddings
    from langchain_community.vectorstores import FAISS

    # Initialize the LLM
    llm = ChatOpenAI(
        model="gpt-3.5-turbo",
        temperature=0.3
    )

    # Create a larger set of examples
    examples = [
        {"input": "How do I install Python?", "output": "Visit python.org and download the installer for your operating system."},
        {"input": "What is a variable?", "output": "A variable is a named storage location in memory that holds a value."},
        {"input": "How to create a list?", "output": "In Python, use square brackets: my_list = [1, 2, 3]"},
        {"input": "What is a function?", "output": "A function is a reusable block of code that performs a specific task."},
        {"input": "How to install packages?", "output": "Use pip: pip install package_name"},
        {"input": "What is a loop?", "output": "A loop is a control structure that repeats a block of code multiple times."},
        {"input": "How to read a file?", "output": "Use open(): with open('file.txt', 'r') as f: content = f.read()"},
        {"input": "What is inheritance?", "output": "Inheritance allows a class to inherit attributes and methods from another class."},
    ]

    # Create example selector that picks most relevant examples
    example_selector = SemanticSimilarityExampleSelector.from_examples(
        examples,
        OpenAIEmbeddings(),
        FAISS,
        k=2  # Select top 2 most similar examples
    )

    # Create example template
    example_template = """
Question: {input}
Answer: {output}"""

    example_prompt = PromptTemplate(
        input_variables=["input", "output"],
        template=example_template
    )

    # Create dynamic few-shot prompt
    dynamic_prompt = FewShotPromptTemplate(
        example_selector=example_selector,
        example_prompt=example_prompt,
        prefix="Answer the following programming questions concisely.\n\nExamples:",
        suffix="\nQuestion: {input}\nAnswer:",
        input_variables=["input"]
    )

    # Create chain
    chain = dynamic_prompt | llm | StrOutputParser()

    # Test with new questions
    test_questions = [
        "How do I update pip?",
        "What is polymorphism?",
        "How to create a dictionary?"
    ]

    for question in test_questions:
        result = chain.invoke({"input": question})
        print(f"Question: {question}")
        print(f"Answer: {result}\n")


if __name__ == "__main__":
    print("\n" + "🚀 ZERO-SHOT AND FEW-SHOT PROMPTING EXAMPLES" + "\n")

    try:
        # Run zero-shot examples
        zero_shot_example()

        # Run few-shot examples
        few_shot_example()

        # Run dynamic few-shot examples
        dynamic_few_shot_example()

        print("\n" + "="*60)
        print("✅ All examples completed successfully!")
        print("="*60 + "\n")

    except Exception as e:
        print(f"\n❌ Error: {e}")
        print("Make sure you have set your OPENAI_API_KEY in a .env file")
