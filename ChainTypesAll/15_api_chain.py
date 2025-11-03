"""
15. APIChain - Make API calls based on natural language
"""

from langchain.chains import APIChain
from langchain_openai import ChatOpenAI
from dotenv import load_dotenv

load_dotenv()

def run_api_chain():
    """APIChain example for interacting with APIs"""

    llm = ChatOpenAI(temperature=0, model="gpt-3.5-turbo")

    # API documentation for a hypothetical weather API
    api_docs = """
    BASE URL: https://api.weather.example.com

    API Documentation:

    The API accepts GET requests to the following endpoints:

    1. GET /current
       Description: Get current weather for a location
       Query Parameters:
         - location (required): City name or coordinates
       Example: GET /current?location=London

    2. GET /forecast
       Description: Get weather forecast
       Query Parameters:
         - location (required): City name
         - days (optional): Number of days (1-7, default: 3)
       Example: GET /forecast?location=Paris&days=5

    3. GET /historical
       Description: Get historical weather data
       Query Parameters:
         - location (required): City name
         - date (required): Date in YYYY-MM-DD format
       Example: GET /historical?location=Tokyo&date=2024-01-15

    Response format: All endpoints return JSON with weather data
    """

    # Create API chain
    api_chain = APIChain.from_llm_and_api_docs(
        llm=llm,
        api_docs=api_docs,
        verbose=True,
        limit_to_domains=["https://api.weather.example.com"]
    )

    print("=== APIChain Example ===\n")

    # Note: This is a demonstration. The actual API calls won't work
    # because it's a hypothetical API
    questions = [
        "What's the current weather in London?",
        "Can you get me a 5-day forecast for Paris?",
        "Show me historical weather for Tokyo on January 15, 2024"
    ]

    for question in questions:
        print(f"\nQuestion: {question}")
        try:
            # In a real scenario, this would make actual API calls
            # For demo purposes, it will show how the chain interprets the question
            answer = api_chain.run(question)
            print(f"Answer: {answer}")
        except Exception as e:
            print(f"Note: This is a demo with a hypothetical API.")
            print(f"The chain would construct: {e}")

    # Example with a real public API (OpenMeteo - no auth required)
    print("\n\n=== Real API Example (OpenMeteo) ===\n")

    real_api_docs = """
    BASE URL: https://api.open-meteo.com

    API Documentation:

    GET /v1/forecast
    Description: Get weather forecast
    Query Parameters:
      - latitude (required): Latitude coordinate
      - longitude (required): Longitude coordinate
      - current_weather (optional): Set to true for current weather

    Example: GET /v1/forecast?latitude=52.52&longitude=13.41&current_weather=true

    Common coordinates:
    - London: latitude=51.5074, longitude=-0.1278
    - Paris: latitude=48.8566, longitude=2.3522
    - New York: latitude=40.7128, longitude=-74.0060
    """

    real_api_chain = APIChain.from_llm_and_api_docs(
        llm=llm,
        api_docs=real_api_docs,
        verbose=True,
        limit_to_domains=["https://api.open-meteo.com"]
    )

    try:
        result = real_api_chain.run("What's the weather in London?")
        print(f"Result: {result}")
    except Exception as e:
        print(f"API call demonstration: {e}")

if __name__ == "__main__":
    run_api_chain()
