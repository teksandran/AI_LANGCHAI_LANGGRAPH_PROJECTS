"""
Example 5: RouterPrompt + RouterAgent + ConditionalEdgeGraph

Purpose: Dynamic routing and decision branching based on input classification
Use Case: Intent classification, domain routing, contextual assistants

Run: python examples/05_router_conditional.py
"""

from typing import TypedDict, List
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langgraph.graph import StateGraph, END
from dotenv import load_dotenv

load_dotenv()

# ===== PROMPTS =====
ROUTER_PROMPT = """Classify the query into ONE category:

1. TECHNICAL - Programming, coding, software development
2. GENERAL - General knowledge, facts, information
3. CREATIVE - Creative writing, brainstorming, content
4. MATH - Mathematical calculations, problem solving
5. CONVERSATIONAL - Greetings, small talk

Query: {query}

Respond with ONLY the category name."""

TECHNICAL_PROMPT = """You are a senior software engineer. Provide clear, practical technical guidance.

Query: {query}"""

GENERAL_PROMPT = """You are a knowledgeable assistant providing factual information.

Query: {query}"""

CREATIVE_PROMPT = """You are a creative writing assistant. Be imaginative and engaging.

Query: {query}"""

MATH_PROMPT = """You are a mathematics expert. Show your work step-by-step.

Query: {query}"""

CONVERSATIONAL_PROMPT = """You are a friendly, warm conversational assistant.

Query: {query}"""

# ===== STATE =====
class RouterState(TypedDict):
    query: str
    classification: str
    response: str
    routing_path: List[str]

# ===== NODES =====
def router_node(state: RouterState) -> RouterState:
    print("\n🧭 ROUTER NODE - Classifying query")
    print(f"   Query: \"{state['query']}\"")

    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)
    prompt = ChatPromptTemplate.from_template(ROUTER_PROMPT)

    response = llm.invoke(prompt.format_messages(query=state["query"]))
    classification = response.content.strip().upper()

    valid_categories = ["TECHNICAL", "GENERAL", "CREATIVE", "MATH", "CONVERSATIONAL"]
    final_classification = classification if classification in valid_categories else "GENERAL"

    print(f"   ➡️ Classified as: {final_classification}")

    return {
        **state,
        "classification": final_classification,
        "routing_path": state["routing_path"] + ["router"]
    }

def create_handler_node(prompt_template: str, handler_name: str):
    def handler_node(state: RouterState) -> RouterState:
        print(f"\n{handler_name}")
        llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.5)
        prompt = ChatPromptTemplate.from_template(prompt_template)

        response = llm.invoke(prompt.format_messages(query=state["query"]))
        print("   ✅ Response generated")

        return {
            **state,
            "response": response.content,
            "routing_path": state["routing_path"] + [handler_name.lower()]
        }
    return handler_node

# ===== GRAPH =====
def route_by_classification(state: RouterState) -> str:
    routes = {
        "TECHNICAL": "technical",
        "GENERAL": "general",
        "CREATIVE": "creative",
        "MATH": "math",
        "CONVERSATIONAL": "conversational"
    }
    route = routes.get(state["classification"], "general")
    print(f"   🔀 Routing to: {route}")
    return route

def create_router_graph() -> StateGraph:
    workflow = StateGraph(RouterState)

    # Add router
    workflow.add_node("router", router_node)

    # Add handlers
    workflow.add_node("technical", create_handler_node(TECHNICAL_PROMPT, "💻 TECHNICAL HANDLER"))
    workflow.add_node("general", create_handler_node(GENERAL_PROMPT, "📚 GENERAL HANDLER"))
    workflow.add_node("creative", create_handler_node(CREATIVE_PROMPT, "🎨 CREATIVE HANDLER"))
    workflow.add_node("math", create_handler_node(MATH_PROMPT, "🧮 MATH HANDLER"))
    workflow.add_node("conversational", create_handler_node(CONVERSATIONAL_PROMPT, "💬 CONVERSATIONAL HANDLER"))

    # Set entry and routing
    workflow.set_entry_point("router")

    workflow.add_conditional_edges(
        "router",
        route_by_classification,
        {
            "technical": "technical",
            "general": "general",
            "creative": "creative",
            "math": "math",
            "conversational": "conversational"
        }
    )

    # All handlers end
    for handler in ["technical", "general", "creative", "math", "conversational"]:
        workflow.add_edge(handler, END)

    return workflow.compile()

# ===== MAIN =====
def main():
    print("=" * 80)
    print("🚀 Router Agent with Conditional Edges Example")
    print("=" * 80)

    graph = create_router_graph()

    queries = [
        "How do I implement a binary search tree in Python?",
        "What is the capital of Japan?",
        "Write a short poem about autumn",
        "Calculate 25 * 47 + 120",
        "Hello! How are you today?"
    ]

    for query in queries:
        print(f"\n📝 Query: {query}")

        result = graph.invoke({
            "query": query,
            "classification": "",
            "response": "",
            "routing_path": []
        })

        print(f"\n📊 Routing Path: {' → '.join(result['routing_path'])}")
        print(f"💡 RESPONSE:\n{result['response']}\n")

if __name__ == "__main__":
    main()
