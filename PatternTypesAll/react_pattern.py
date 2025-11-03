"""
ReAct Pattern (Reason + Act)
A pattern where the agent reasons about what to do and then acts on it iteratively.
"""

from langchain_openai import ChatOpenAI
from langchain.agents import AgentExecutor, create_react_agent
from langchain.tools import Tool
from langchain import hub
import os

# Define some example tools
def calculate_sum(input_str: str) -> str:
    """Calculate the sum of two numbers separated by comma"""
    try:
        numbers = [float(x.strip()) for x in input_str.split(',')]
        return str(sum(numbers))
    except Exception as e:
        return f"Error: {str(e)}"

def get_current_weather(location: str) -> str:
    """Get the current weather for a location"""
    # Simulated weather data
    weather_data = {
        "New York": "Sunny, 72°F",
        "London": "Rainy, 60°F",
        "Tokyo": "Cloudy, 68°F"
    }
    return weather_data.get(location, f"Weather data not available for {location}")

def search_wikipedia(query: str) -> str:
    """Search Wikipedia for information"""
    return f"Wikipedia summary for '{query}': This is a simulated response. In production, use the Wikipedia API."

# Create tools
tools = [
    Tool(
        name="Calculator",
        func=calculate_sum,
        description="Useful for calculating the sum of numbers. Input should be comma-separated numbers like '5, 10, 15'"
    ),
    Tool(
        name="Weather",
        func=get_current_weather,
        description="Get current weather for a location. Input should be a city name like 'New York'"
    ),
    Tool(
        name="Wikipedia",
        func=search_wikipedia,
        description="Search Wikipedia for information. Input should be a search query"
    )
]

def run_react_agent(query: str, api_key: str = None):
    """
    Run a ReAct agent with the given query

    Args:
        query: The user's question or task
        api_key: OpenAI API key (uses env variable if not provided)
    """
    # Initialize LLM
    llm = ChatOpenAI(
        temperature=0,
        model="gpt-3.5-turbo",
        api_key=api_key or os.getenv("OPENAI_API_KEY")
    )

    # Get the ReAct prompt from LangChain hub
    # Or use a custom prompt
    try:
        prompt = hub.pull("hwchase17/react")
    except:
        # Fallback to custom prompt if hub is not available
        from langchain.prompts import PromptTemplate
        template = """Answer the following questions as best you can. You have access to the following tools:

{tools}

Use the following format:

Question: the input question you must answer
Thought: you should always think about what to do
Action: the action to take, should be one of [{tool_names}]
Action Input: the input to the action
Observation: the result of the action
... (this Thought/Action/Action Input/Observation can repeat N times)
Thought: I now know the final answer
Final Answer: the final answer to the original input question

Begin!

Question: {input}
Thought:{agent_scratchpad}"""

        prompt = PromptTemplate.from_template(template)

    # Create agent
    agent = create_react_agent(llm, tools, prompt)

    # Create agent executor
    agent_executor = AgentExecutor(
        agent=agent,
        tools=tools,
        verbose=True,
        handle_parsing_errors=True,
        max_iterations=5
    )

    # Run the agent
    result = agent_executor.invoke({"input": query})

    return result

if __name__ == "__main__":
    # Example usage
    print("=" * 80)
    print("ReAct Pattern Example")
    print("=" * 80)

    # Example queries
    queries = [
        "What is the weather in New York and Tokyo combined with the sum of 10 and 20?",
        "Calculate the sum of 15, 25, and 35",
        "What's the weather like in London?"
    ]

    for query in queries:
        print(f"\n\nQuery: {query}")
        print("-" * 80)
        try:
            result = run_react_agent(query)
            print(f"\nFinal Answer: {result['output']}")
        except Exception as e:
            print(f"Error: {str(e)}")
            print("Note: Make sure to set OPENAI_API_KEY environment variable")
