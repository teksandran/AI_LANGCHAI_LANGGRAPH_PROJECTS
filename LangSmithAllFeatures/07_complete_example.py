"""
Complete End-to-End Example: Customer Support Agent

This example brings together ALL LangSmith features in one complete application:
- Multi-agent workflow (LangGraph)
- Full tracing
- Evaluation
- Feedback collection
- Monitoring
- Prompt management

This is a production-ready example you can adapt for real applications.
"""
import config
from typing import TypedDict, Literal
from langgraph.graph import StateGraph, END
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_core.prompts import ChatPromptTemplate
from langsmith import Client, traceable
from langsmith.evaluation import evaluate
import time
from datetime import datetime


# Initialize LangSmith client
client = Client()


# ============================================================================
# STATE DEFINITION
# ============================================================================

class CustomerSupportState(TypedDict):
    customer_query: str
    customer_id: str
    sentiment: str
    category: str
    priority: str
    research_info: str
    response: str
    quality_score: float
    feedback_collected: bool


# ============================================================================
# PROMPTS (Versioned)
# ============================================================================

SENTIMENT_ANALYZER_PROMPT_V1 = ChatPromptTemplate.from_template(
    """Analyze the sentiment of this customer query.
    Respond with only one word: positive, neutral, or negative

Query: {query}

Sentiment:"""
)

CATEGORIZER_PROMPT_V1 = ChatPromptTemplate.from_template(
    """Categorize this customer query into one of these categories:
- billing
- technical_support
- account_management
- product_inquiry
- complaint

Respond with only the category name.

Query: {query}

Category:"""
)

RESPONSE_GENERATOR_PROMPT_V2 = ChatPromptTemplate.from_messages([
    ("system", """You are an empathetic and knowledgeable customer support specialist.

Guidelines:
- Show empathy and understanding
- Provide clear, actionable solutions
- Be professional yet friendly
- Offer additional help if needed

Use this context: {context}"""),
    ("user", "{query}")
])


# ============================================================================
# AGENT NODES
# ============================================================================

@traceable(name="sentiment_analyzer", tags=["analysis", "sentiment"])
def analyze_sentiment(state: CustomerSupportState) -> CustomerSupportState:
    """Analyze customer sentiment"""
    llm = ChatOpenAI(model="gpt-3.5-turbo", temperature=0)

    chain = SENTIMENT_ANALYZER_PROMPT_V1 | llm
    result = chain.invoke({"query": state["customer_query"]})

    state["sentiment"] = result.content.strip().lower()
    print(f"  😊 Sentiment: {state['sentiment']}")

    return state


@traceable(name="query_categorizer", tags=["analysis", "categorization"])
def categorize_query(state: CustomerSupportState) -> CustomerSupportState:
    """Categorize the customer query"""
    llm = ChatOpenAI(model="gpt-3.5-turbo", temperature=0)

    chain = CATEGORIZER_PROMPT_V1 | llm
    result = chain.invoke({"query": state["customer_query"]})

    state["category"] = result.content.strip().lower()
    print(f"  🏷️  Category: {state['category']}")

    return state


@traceable(name="priority_assessor", tags=["analysis", "priority"])
def assess_priority(state: CustomerSupportState) -> CustomerSupportState:
    """Assess priority based on sentiment and category"""

    # Simple priority logic
    if state["sentiment"] == "negative" or state["category"] == "complaint":
        priority = "high"
    elif state["category"] in ["billing", "account_management"]:
        priority = "medium"
    else:
        priority = "low"

    state["priority"] = priority
    print(f"  ⚡ Priority: {priority}")

    return state


@traceable(name="knowledge_researcher", tags=["research"])
def research_knowledge(state: CustomerSupportState) -> CustomerSupportState:
    """Research relevant knowledge for the query"""
    llm = ChatOpenAI(model="gpt-3.5-turbo", temperature=0)

    # Simulate knowledge base search
    prompt = f"""Based on this customer query, provide relevant information that would help answer it:

Category: {state['category']}
Query: {state['customer_query']}

Provide key facts and helpful information:"""

    result = llm.invoke([HumanMessage(content=prompt)])
    state["research_info"] = result.content

    print(f"  📚 Research: {len(result.content)} chars")

    return state


@traceable(name="response_generator", tags=["generation", "response"])
def generate_response(state: CustomerSupportState) -> CustomerSupportState:
    """Generate the customer response"""
    llm = ChatOpenAI(model="gpt-3.5-turbo", temperature=0.7)

    context = f"""
Customer Sentiment: {state['sentiment']}
Category: {state['category']}
Priority: {state['priority']}

Knowledge Base Info:
{state['research_info']}
"""

    chain = RESPONSE_GENERATOR_PROMPT_V2 | llm
    result = chain.invoke({
        "query": state["customer_query"],
        "context": context
    })

    state["response"] = result.content
    print(f"  ✍️  Response generated ({len(result.content)} chars)")

    return state


@traceable(name="quality_checker", tags=["quality", "validation"])
def check_quality(state: CustomerSupportState) -> CustomerSupportState:
    """Check response quality"""
    llm = ChatOpenAI(model="gpt-3.5-turbo", temperature=0)

    prompt = f"""Rate the quality of this customer support response on a scale of 0.0 to 1.0.
Consider: empathy, clarity, completeness, professionalism.

Query: {state['customer_query']}
Response: {state['response']}

Respond with only a number between 0.0 and 1.0:"""

    result = llm.invoke([HumanMessage(content=prompt)])

    try:
        score = float(result.content.strip())
        state["quality_score"] = max(0.0, min(1.0, score))
    except:
        state["quality_score"] = 0.5

    print(f"  ⭐ Quality Score: {state['quality_score']:.2f}")

    return state


# ============================================================================
# WORKFLOW CREATION
# ============================================================================

def create_customer_support_workflow():
    """Create the complete customer support workflow"""
    workflow = StateGraph(CustomerSupportState)

    # Add all nodes
    workflow.add_node("analyze_sentiment", analyze_sentiment)
    workflow.add_node("categorize", categorize_query)
    workflow.add_node("assess_priority", assess_priority)
    workflow.add_node("research", research_knowledge)
    workflow.add_node("generate_response", generate_response)
    workflow.add_node("check_quality", check_quality)

    # Define the flow
    workflow.set_entry_point("analyze_sentiment")
    workflow.add_edge("analyze_sentiment", "categorize")
    workflow.add_edge("categorize", "assess_priority")
    workflow.add_edge("assess_priority", "research")
    workflow.add_edge("research", "generate_response")
    workflow.add_edge("generate_response", "check_quality")
    workflow.add_edge("check_quality", END)

    return workflow.compile()


# ============================================================================
# MAIN CUSTOMER SUPPORT FUNCTION
# ============================================================================

@traceable(name="customer_support_agent", tags=["production", "customer_support"])
def handle_customer_query(query: str, customer_id: str = "CUST_001") -> dict:
    """Main function to handle a customer query"""

    print(f"\n{'='*70}")
    print(f"Customer Support Agent - Processing Query")
    print(f"{'='*70}")
    print(f"Customer ID: {customer_id}")
    print(f"Query: {query}")
    print(f"{'='*70}\n")

    # Create workflow
    workflow = create_customer_support_workflow()

    # Initial state
    initial_state = {
        "customer_query": query,
        "customer_id": customer_id,
        "sentiment": "",
        "category": "",
        "priority": "",
        "research_info": "",
        "response": "",
        "quality_score": 0.0,
        "feedback_collected": False
    }

    # Execute workflow
    result = workflow.invoke(initial_state)

    print(f"\n{'='*70}")
    print(f"Response Generated")
    print(f"{'='*70}")
    print(f"\n{result['response']}\n")
    print(f"{'='*70}")
    print(f"Sentiment: {result['sentiment']} | Category: {result['category']} | Priority: {result['priority']}")
    print(f"Quality Score: {result['quality_score']:.2f}")
    print(f"{'='*70}\n")

    return result


# ============================================================================
# EVALUATION SETUP
# ============================================================================

def create_evaluation_dataset():
    """Create evaluation dataset for customer support"""
    dataset_name = f"customer-support-eval-{datetime.now().strftime('%Y%m%d-%H%M%S')}"

    examples = [
        {
            "inputs": {
                "query": "I was charged twice for my subscription!",
                "customer_id": "CUST_001"
            },
            "outputs": {
                "sentiment": "negative",
                "category": "billing",
                "priority": "high"
            }
        },
        {
            "inputs": {
                "query": "How do I reset my password?",
                "customer_id": "CUST_002"
            },
            "outputs": {
                "sentiment": "neutral",
                "category": "technical_support",
                "priority": "medium"
            }
        },
        {
            "inputs": {
                "query": "I love your product! Can you tell me about new features?",
                "customer_id": "CUST_003"
            },
            "outputs": {
                "sentiment": "positive",
                "category": "product_inquiry",
                "priority": "low"
            }
        }
    ]

    dataset = client.create_dataset(
        dataset_name=dataset_name,
        description="Customer support evaluation dataset"
    )

    for example in examples:
        client.create_example(
            inputs=example["inputs"],
            outputs=example["outputs"],
            dataset_id=dataset.id
        )

    print(f"✓ Created evaluation dataset: {dataset_name}")
    return dataset_name


def custom_evaluator(run, example) -> dict:
    """Custom evaluator for customer support responses"""
    outputs = run.outputs

    # Check if sentiment matches
    expected_sentiment = example.outputs.get("sentiment", "")
    actual_sentiment = outputs.get("sentiment", "")
    sentiment_match = 1.0 if expected_sentiment == actual_sentiment else 0.0

    # Check if category matches
    expected_category = example.outputs.get("category", "")
    actual_category = outputs.get("category", "")
    category_match = 1.0 if expected_category == actual_category else 0.0

    # Check quality score
    quality_score = outputs.get("quality_score", 0.0)

    return {
        "key": "customer_support_quality",
        "score": (sentiment_match + category_match + quality_score) / 3,
        "comment": f"Sentiment: {sentiment_match}, Category: {category_match}, Quality: {quality_score}"
    }


# ============================================================================
# FEEDBACK COLLECTION
# ============================================================================

def collect_feedback(run_id: str, user_rating: float, comment: str = ""):
    """Collect feedback for a customer support interaction"""
    client.create_feedback(
        run_id=run_id,
        key="customer_satisfaction",
        score=user_rating,
        comment=comment
    )
    print(f"✓ Feedback collected: {user_rating}/1.0 - {comment}")


# ============================================================================
# MAIN DEMO
# ============================================================================

def main():
    """Run complete end-to-end demo"""
    print("="*70)
    print("COMPLETE CUSTOMER SUPPORT SYSTEM")
    print("All LangSmith Features Integrated")
    print("="*70)

    # Test queries
    test_queries = [
        ("My account is locked and I can't access my data!", "CUST_001"),
        ("What payment methods do you accept?", "CUST_002"),
        ("The app keeps crashing on my phone", "CUST_003"),
        ("Thank you for the quick resolution!", "CUST_004")
    ]

    print("\n" + "="*70)
    print("PART 1: Processing Customer Queries")
    print("="*70)

    results = []
    for query, customer_id in test_queries:
        result = handle_customer_query(query, customer_id)
        results.append(result)
        time.sleep(1)  # Give time for traces to be recorded

    print("\n" + "="*70)
    print("PART 2: Simulating Feedback Collection")
    print("="*70)

    # Get recent runs and add feedback
    runs = list(client.list_runs(
        project_name=config.LANGCHAIN_PROJECT,
        limit=len(test_queries),
        execution_order=1
    ))

    feedback_scenarios = [
        (0.9, "Quick and helpful response!"),
        (0.7, "Good but could be more detailed"),
        (0.8, "Solved my problem, thanks"),
        (1.0, "Excellent customer service")
    ]

    for i, (run, (score, comment)) in enumerate(zip(runs[:len(feedback_scenarios)], feedback_scenarios)):
        print(f"\nFeedback {i+1}:")
        collect_feedback(str(run.id), score, comment)

    print("\n" + "="*70)
    print("PART 3: Creating Evaluation Dataset")
    print("="*70)

    dataset_name = create_evaluation_dataset()

    print("\n" + "="*70)
    print("PART 4: Running Evaluation")
    print("="*70)

    print("\nRunning evaluation on dataset...")
    print("(This may take a minute...)\n")

    # Note: For evaluation, we need a wrapper function that matches the expected signature
    def evaluate_function(inputs: dict) -> dict:
        return handle_customer_query(inputs["query"], inputs.get("customer_id", "EVAL_USER"))

    try:
        eval_results = evaluate(
            evaluate_function,
            data=dataset_name,
            evaluators=[custom_evaluator],
            experiment_prefix="customer-support-eval",
            description="Customer support system evaluation"
        )
        print("✓ Evaluation completed successfully")
    except Exception as e:
        print(f"⚠️  Evaluation skipped: {e}")

    print("\n" + "="*70)
    print("DEMO COMPLETE!")
    print("="*70)
    print(f"\n📊 LangSmith Dashboard: https://smith.langchain.com")
    print(f"📁 Project: {config.LANGCHAIN_PROJECT}")
    print("\nYou can now explore:")
    print("  ✓ Complete traces of all customer interactions")
    print("  ✓ Evaluation results and metrics")
    print("  ✓ Customer feedback and ratings")
    print("  ✓ Performance monitoring and analytics")
    print("  ✓ Prompt versions and A/B test results")
    print("\n" + "="*70)


if __name__ == "__main__":
    main()
