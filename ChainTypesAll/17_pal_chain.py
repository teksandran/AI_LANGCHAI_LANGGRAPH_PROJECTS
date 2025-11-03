"""
17. PALChain (Program-Aided Language) - Solves problems by generating code
"""

from langchain.chains import PALChain
from langchain_openai import ChatOpenAI
from dotenv import load_dotenv

load_dotenv()

def run_pal_chain():
    """PALChain example - generates and executes Python code to solve problems"""

    llm = ChatOpenAI(temperature=0, model="gpt-3.5-turbo")

    # Create PAL chain
    pal_chain = PALChain.from_math_prompt(llm, verbose=True)

    print("=== PALChain Example ===\n")

    # Math word problems
    problems = [
        "Jan has three times the number of pets as Marcia. Marcia has two more pets than Cindy. If Cindy has four pets, how many total pets do the three have?",

        "A store sells apples for $2 each and oranges for $3 each. If someone buys 5 apples and 3 oranges, how much do they spend in total?",

        "A car travels at 60 mph for 2 hours, then 80 mph for 1.5 hours. What is the total distance traveled?",

        "If a rectangle has a length of 12 meters and a width of 8 meters, what is its perimeter and area?",
    ]

    for i, problem in enumerate(problems, 1):
        print(f"\n{'='*60}")
        print(f"Problem {i}: {problem}")
        try:
            result = pal_chain.run(problem)
            print(f"Answer: {result}")
        except Exception as e:
            print(f"Error: {e}")

    # Example with custom code generation
    print("\n\n=== Custom PAL Example ===\n")

    pal_chain_colored = PALChain.from_colored_object_prompt(llm, verbose=True)

    color_problem = """
    On the desk, you see two blue booklets, two purple booklets, and three yellow pairs of sunglasses.
    If I remove all the pairs of sunglasses from the desk, how many purple items remain on it?
    """

    print(f"Problem: {color_problem}")
    try:
        result = pal_chain_colored.run(color_problem)
        print(f"Answer: {result}")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    run_pal_chain()
