import os
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
load_dotenv()

openai_api_key=os.getenv("OPENAI_API_KEY")
print(f"Your OpenAI API Key is: {openai_api_key[:8]}********")  # Masked for security

llm=ChatOpenAI(model="gpt-4o-mini",openai_api_key=openai_api_key)
response=llm.invoke("langchain tips and tricks")
print(response.content)