"""
Chain-of-Thought (CoT) Prompting Examples
==========================================
Demonstrates how to get LLMs to show their reasoning process step-by-step.

CoT improves performance on complex reasoning tasks by prompting the model
to break down problems into intermediate steps.
"""

from langchain_openai import ChatOpenAI
from langchain_core.prompts import PromptTemplate, ChatPromptTemplate, FewShotChatMessagePromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.messages import SystemMessage, HumanMessage, AIMessage
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


def basic_cot_example():
    """
    Basic Chain-of-Thought: Simply ask the model to think step-by-step.
    """
    print("\n" + "="*60)
    print("BASIC CHAIN-OF-THOUGHT (Zero-Shot CoT)")
    print("="*60 + "\n")

    # Initialize the LLM
    llm = ChatOpenAI(
        model="gpt-3.5-turbo",
        temperature=0.3
    )

    # Simple prompt that encourages step-by-step thinking
    prompt = PromptTemplate(
        input_variables=["question"],
        template="""Question: {question}

Let's think step by step to solve this problem:"""
    )

    # Create chain
    chain = prompt | llm | StrOutputParser()

    # Example 1: Math Problem
    print("Example 1 - Math Problem:")
    question1 = "If a store has 15 apples and sells 40% of them in the morning, then receives a shipment of 25 more apples, how many apples does the store have now?"
    result1 = chain.invoke({"question": question1})
    print(f"Question: {question1}")
    print(f"Answer:\n{result1}\n")

    # Example 2: Logic Problem
    print("\nExample 2 - Logic Problem:")
    question2 = "If all roses are flowers and some flowers fade quickly, can we conclude that some roses fade quickly?"
    result2 = chain.invoke({"question": question2})
    print(f"Question: {question2}")
    print(f"Answer:\n{result2}\n")

    # Example 3: Real-world Reasoning
    print("\nExample 3 - Real-world Reasoning:")
    question3 = "A restaurant bill is $85. If you want to leave a 20% tip and split the total equally among 4 people, how much does each person pay?"
    result3 = chain.invoke({"question": question3})
    print(f"Question: {question3}")
    print(f"Answer:\n{result3}\n")


def few_shot_cot_example():
    """
    Few-Shot Chain-of-Thought: Provide examples with reasoning steps.
    This is the most effective CoT approach for complex reasoning tasks.
    """
    print("\n" + "="*60)
    print("FEW-SHOT CHAIN-OF-THOUGHT")
    print("="*60 + "\n")

    # Initialize the LLM
    llm = ChatOpenAI(
        model="gpt-3.5-turbo",
        temperature=0.3
    )

    # Define examples with step-by-step reasoning
    examples = [
        {
            "question": "Roger has 5 tennis balls. He buys 2 more cans of tennis balls. Each can has 3 tennis balls. How many tennis balls does he have now?",
            "answer": """Let me solve this step by step:

Step 1: Count initial tennis balls
- Roger starts with: 5 tennis balls

Step 2: Calculate balls from new cans
- Number of cans bought: 2
- Balls per can: 3
- Balls from new cans: 2 × 3 = 6 tennis balls

Step 3: Calculate total
- Initial balls: 5
- New balls: 6
- Total: 5 + 6 = 11 tennis balls

Answer: Roger has 11 tennis balls now."""
        },
        {
            "question": "The cafeteria had 23 apples. If they used 20 to make lunch and bought 6 more, how many apples do they have?",
            "answer": """Let me solve this step by step:

Step 1: Count initial apples
- Starting amount: 23 apples

Step 2: Subtract apples used
- Used for lunch: 20 apples
- Remaining: 23 - 20 = 3 apples

Step 3: Add new apples
- Remaining: 3 apples
- Bought: 6 apples
- Total: 3 + 6 = 9 apples

Answer: The cafeteria has 9 apples."""
        }
    ]

    # Create the example prompt template
    example_prompt = ChatPromptTemplate.from_messages([
        ("human", "{question}"),
        ("ai", "{answer}")
    ])

    # Create few-shot prompt
    few_shot_prompt = FewShotChatMessagePromptTemplate(
        example_prompt=example_prompt,
        examples=examples,
    )

    # Create the final prompt
    final_prompt = ChatPromptTemplate.from_messages([
        ("system", "You are a helpful assistant that solves math problems step by step. Always show your reasoning process clearly."),
        few_shot_prompt,
        ("human", "{question}")
    ])

    # Create chain
    chain = final_prompt | llm | StrOutputParser()

    # Test with new problems
    print("Testing Few-Shot CoT with new problems:\n")

    test_questions = [
        "A parking lot has 12 cars. 5 more cars arrive and then 3 cars leave. How many cars are in the parking lot?",
        "Sarah has $50. She buys 3 books at $12 each. How much money does she have left?"
    ]

    for i, question in enumerate(test_questions, 1):
        result = chain.invoke({"question": question})
        print(f"Problem {i}:")
        print(f"Question: {question}")
        print(f"Solution:\n{result}\n")
        print("-" * 60 + "\n")


def structured_cot_example():
    """
    Structured Chain-of-Thought: Use a specific format for reasoning.
    """
    print("\n" + "="*60)
    print("STRUCTURED CHAIN-OF-THOUGHT")
    print("="*60 + "\n")

    # Initialize the LLM
    llm = ChatOpenAI(
        model="gpt-3.5-turbo",
        temperature=0.3
    )

    # Create a structured prompt
    prompt = ChatPromptTemplate.from_messages([
        ("system", """You are an expert problem solver. For every problem, follow this structure:

1. UNDERSTAND: Restate the problem in your own words
2. IDENTIFY: List the key information and what we need to find
3. PLAN: Describe your approach to solve the problem
4. EXECUTE: Work through the solution step by step
5. VERIFY: Check if your answer makes sense
6. ANSWER: Provide the final answer clearly"""),
        ("human", "{question}")
    ])

    # Create chain
    chain = prompt | llm | StrOutputParser()

    # Example problems
    print("Example 1 - Word Problem:")
    question1 = "A train travels 120 miles in 2 hours. If it maintains the same speed, how far will it travel in 5 hours?"
    result1 = chain.invoke({"question": question1})
    print(f"Question: {question1}")
    print(f"Solution:\n{result1}\n")

    print("\n" + "-"*60 + "\n")

    print("Example 2 - Complex Scenario:")
    question2 = "A company has 50 employees. They hire 20% more employees, but then 10 employees leave. What percentage of the original workforce remains?"
    result2 = chain.invoke({"question": question2})
    print(f"Question: {question2}")
    print(f"Solution:\n{result2}\n")


def self_consistency_cot_example():
    """
    Self-Consistency CoT: Generate multiple reasoning paths and select the most consistent answer.
    This improves accuracy on complex reasoning tasks.
    """
    print("\n" + "="*60)
    print("SELF-CONSISTENCY CHAIN-OF-THOUGHT")
    print("="*60 + "\n")

    # Initialize the LLM with higher temperature for diversity
    llm = ChatOpenAI(
        model="gpt-3.5-turbo",
        temperature=0.7
    )

    # Create prompt
    prompt = PromptTemplate(
        input_variables=["question"],
        template="""Question: {question}

Let's solve this step by step:"""
    )

    # Create chain
    chain = prompt | llm | StrOutputParser()

    # Problem to solve
    question = "In a class of 30 students, 60% are girls. Of the girls, 25% play soccer. How many girls play soccer?"

    print(f"Question: {question}\n")
    print("Generating multiple reasoning paths...\n")

    # Generate multiple solutions
    num_samples = 3
    solutions = []

    for i in range(num_samples):
        print(f"Reasoning Path {i+1}:")
        print("-" * 40)
        solution = chain.invoke({"question": question})
        solutions.append(solution)
        print(solution)
        print("\n")

    # Now use another LLM call to find the most consistent answer
    consistency_prompt = ChatPromptTemplate.from_messages([
        ("system", "You are an expert at analyzing mathematical reasoning. Review multiple solution paths and determine the most consistent and correct final answer."),
        ("human", """Question: {question}

Here are multiple reasoning paths:

{solutions}

Analyze these solutions and provide:
1. The most consistent final answer
2. Brief explanation of which reasoning was most sound
""")
    ])

    consistency_chain = consistency_prompt | llm | StrOutputParser()

    solutions_text = "\n\n".join([f"Solution {i+1}:\n{sol}" for i, sol in enumerate(solutions)])

    final_analysis = consistency_chain.invoke({
        "question": question,
        "solutions": solutions_text
    })

    print("="*60)
    print("FINAL ANALYSIS:")
    print("="*60)
    print(final_analysis)


def cot_with_code_example():
    """
    Chain-of-Thought for Code Generation: Break down coding problems step by step.
    """
    print("\n" + "="*60)
    print("CHAIN-OF-THOUGHT FOR CODE GENERATION")
    print("="*60 + "\n")

    # Initialize the LLM
    llm = ChatOpenAI(
        model="gpt-3.5-turbo",
        temperature=0.3
    )

    # Create prompt for code generation with reasoning
    prompt = ChatPromptTemplate.from_messages([
        ("system", """You are an expert programmer. When asked to write code:
1. First, break down the problem into steps
2. Explain your approach
3. Then provide the complete, working code
4. Finally, explain how to use it"""),
        ("human", "{task}")
    ])

    # Create chain
    chain = prompt | llm | StrOutputParser()

    # Example task
    task = "Write a Python function that takes a list of numbers and returns the second largest number. Handle edge cases."

    print(f"Task: {task}\n")
    print("Solution with Chain-of-Thought:\n")

    result = chain.invoke({"task": task})
    print(result)


if __name__ == "__main__":
    print("\n" + "🧠 CHAIN-OF-THOUGHT PROMPTING EXAMPLES" + "\n")

    try:
        # Run basic CoT
        basic_cot_example()

        # Run few-shot CoT (most effective)
        few_shot_cot_example()

        # Run structured CoT
        structured_cot_example()

        # Run self-consistency CoT
        self_consistency_cot_example()

        # Run CoT for code generation
        cot_with_code_example()

        print("\n" + "="*60)
        print("✅ All Chain-of-Thought examples completed successfully!")
        print("="*60 + "\n")

    except Exception as e:
        print(f"\n❌ Error: {e}")
        print("Make sure you have set your OPENAI_API_KEY in a .env file")
