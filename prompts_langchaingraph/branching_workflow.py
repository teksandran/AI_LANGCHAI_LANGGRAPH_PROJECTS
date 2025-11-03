import os
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langgraph.graph import StateGraph,END
load_dotenv()

openai_api_key=os.getenv("OPENAI_API_KEY")
print(f"Your OpenAI API Key is: {openai_api_key[:8]}********")  # Masked for security

#Define State
class State(dict):
    input:str
    summary:str
#Nodes

def summarize(state):
    llm=ChatOpenAI(model="gpt-4o-mini",openai_api_key=openai_api_key)   
    response = llm.invoke(f"Summarize: {state['input']}")
    return {"summary": response.content}

graph=StateGraph(State)
graph.add_node("summarize",summarize)
graph.add_edge("summarize",END)
graph.set_entry_point("summarize")
app=graph.compile()
result=app.invoke({"input": "LangGraph allows complex agent orchestration."})
print(result["summary"])