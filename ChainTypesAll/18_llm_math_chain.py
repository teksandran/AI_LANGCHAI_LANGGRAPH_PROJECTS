"""
18. LLMMathChain - Solve math problems using LLM and Python REPL
"""

from langchain.chains import LLMMathChain
from langchain_openai import ChatOpenAI
from dotenv import load_dotenv

load_dotenv()

def run_llm_math_chain():
    """LLMMathChain example for solving math problems"""

    llm = ChatOpenAI(temperature=0, model="gpt-3.5-turbo")

    # Create LLMMathChain
    math_chain = LLMMathChain.from_llm(llm, verbose=True)

    print("=== LLMMathChain Example ===\n")

    # Various math problems
    problems = [
        "What is 13 raised to the power of 4?",
        "What is the square root of 144?",
        "Calculate: (123 + 456) * 789",
        "What is 25% of 840?",
        "If I have $1000 and invest it at 5% annual interest for 3 years (simple interest), how much will I have?",
        "What is the sum of all numbers from 1 to 100?",
        "Calculate the area of a circle with radius 7 (use pi = 3.14159)",
        "What is 15 factorial?",
        "Solve: 3x + 7 = 22, what is x?",
        "What is the average of 12, 15, 18, 22, and 33?"
    ]

    for i, problem in enumerate(problems, 1):
        print(f"\n{'='*60}")
        print(f"Problem {i}: {problem}")
        try:
            result = math_chain.run(problem)
            print(f"Answer: {result}")
        except Exception as e:
            print(f"Error solving problem: {e}")

    # Example with direct calculation
    print("\n\n=== Complex Calculation Example ===\n")

    complex_problem = """
    A company's revenue grows according to this pattern:
    - Year 1: $100,000
    - Each subsequent year: previous year * 1.15
    What will be the revenue in year 5?
    """

    print(f"Problem: {complex_problem}")
    try:
        result = math_chain.run(complex_problem)
        print(f"Answer: {result}")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    run_llm_math_chain()
