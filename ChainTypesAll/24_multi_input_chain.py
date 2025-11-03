"""
24. MultiInputChain - Handle multiple inputs and combine them
"""

from langchain.chains import LLMChain, SequentialChain, TransformChain
from langchain.prompts import PromptTemplate
from langchain_openai import ChatOpenAI
from dotenv import load_dotenv

load_dotenv()

def run_multi_input_chain():
    """MultiInputChain example - handles multiple inputs"""

    llm = ChatOpenAI(temperature=0.7, model="gpt-3.5-turbo")

    print("=== MultiInputChain Example ===\n")

    # Example 1: Combine multiple text inputs
    print("1. COMBINING MULTIPLE TEXT INPUTS:\n")

    def combine_inputs(inputs: dict) -> dict:
        """Combine multiple inputs into a structured format"""
        user_info = f"Name: {inputs['name']}, Age: {inputs['age']}, Location: {inputs['location']}"
        preferences = f"Interests: {inputs['interests']}, Skills: {inputs['skills']}"
        combined = f"{user_info}\n{preferences}"

        return {
            "combined_info": combined,
            "name": inputs['name']
        }

    combine_chain = TransformChain(
        input_variables=["name", "age", "location", "interests", "skills"],
        output_variables=["combined_info", "name"],
        transform=combine_inputs
    )

    profile_prompt = PromptTemplate(
        template="""Create a professional bio based on this information:

        {combined_info}

        Write a compelling 2-sentence bio for {name}:""",
        input_variables=["combined_info", "name"]
    )

    profile_chain = LLMChain(llm=llm, prompt=profile_prompt, output_key="bio")

    multi_input_sequential = SequentialChain(
        chains=[combine_chain, profile_chain],
        input_variables=["name", "age", "location", "interests", "skills"],
        output_variables=["combined_info", "bio"],
        verbose=True
    )

    result = multi_input_sequential({
        "name": "Alice Johnson",
        "age": "28",
        "location": "San Francisco",
        "interests": "AI, Machine Learning, Photography",
        "skills": "Python, Data Science, Cloud Computing"
    })

    print(f"Bio: {result['bio']}\n")

    # Example 2: Multiple data sources
    print("\n2. PROCESSING MULTIPLE DATA SOURCES:\n")

    def merge_data_sources(inputs: dict) -> dict:
        """Merge data from different sources"""
        # Simulate merging user data, purchase history, and preferences
        user_data = inputs['user_data']
        purchase_history = inputs['purchase_history']
        preferences = inputs['preferences']

        merged_context = f"""
        User Information: {user_data}
        Recent Purchases: {purchase_history}
        Preferences: {preferences}
        """

        return {"merged_context": merged_context}

    merge_chain = TransformChain(
        input_variables=["user_data", "purchase_history", "preferences"],
        output_variables=["merged_context"],
        transform=merge_data_sources
    )

    recommendation_prompt = PromptTemplate(
        template="""Based on the following information, suggest 3 personalized product recommendations:

        {merged_context}

        Recommendations:""",
        input_variables=["merged_context"]
    )

    recommendation_chain = LLMChain(
        llm=llm,
        prompt=recommendation_prompt,
        output_key="recommendations"
    )

    recommendation_sequential = SequentialChain(
        chains=[merge_chain, recommendation_chain],
        input_variables=["user_data", "purchase_history", "preferences"],
        output_variables=["recommendations"],
        verbose=True
    )

    result = recommendation_sequential({
        "user_data": "Tech enthusiast, software developer, age 30",
        "purchase_history": "MacBook Pro, wireless keyboard, USB-C hub",
        "preferences": "Productivity tools, minimalist design, eco-friendly products"
    })

    print(f"Recommendations: {result['recommendations']}\n")

    # Example 3: Multi-step with different inputs at each step
    print("\n3. MULTI-STEP WITH DIFFERENT INPUTS:\n")

    # Step 1: Analyze product
    product_analysis_prompt = PromptTemplate(
        template="Analyze this product and list its key features: {product_name}",
        input_variables=["product_name"]
    )
    product_chain = LLMChain(
        llm=llm,
        prompt=product_analysis_prompt,
        output_key="features"
    )

    # Step 2: Compare with competitor
    comparison_prompt = PromptTemplate(
        template="""Compare these features:

        Our Product Features: {features}
        Competitor: {competitor_name}

        Provide a competitive analysis:""",
        input_variables=["features", "competitor_name"]
    )
    comparison_chain = LLMChain(
        llm=llm,
        prompt=comparison_prompt,
        output_key="comparison"
    )

    # Step 3: Create marketing copy
    marketing_prompt = PromptTemplate(
        template="""Based on this competitive analysis, create marketing copy for {target_audience}:

        Analysis: {comparison}

        Marketing copy:""",
        input_variables=["comparison", "target_audience"]
    )
    marketing_chain = LLMChain(
        llm=llm,
        prompt=marketing_prompt,
        output_key="marketing_copy"
    )

    multi_step_chain = SequentialChain(
        chains=[product_chain, comparison_chain, marketing_chain],
        input_variables=["product_name", "competitor_name", "target_audience"],
        output_variables=["features", "comparison", "marketing_copy"],
        verbose=True
    )

    result = multi_step_chain({
        "product_name": "Smart Fitness Tracker Pro",
        "competitor_name": "FitBit Charge 5",
        "target_audience": "health-conscious millennials"
    })

    print(f"Features: {result['features']}")
    print(f"\nComparison: {result['comparison']}")
    print(f"\nMarketing Copy: {result['marketing_copy']}\n")

    # Example 4: Conditional inputs
    print("\n4. CONDITIONAL MULTI-INPUT PROCESSING:\n")

    def process_conditional_inputs(inputs: dict) -> dict:
        """Process inputs conditionally based on user type"""
        user_type = inputs.get('user_type', 'standard')
        name = inputs['name']
        query = inputs['query']

        if user_type == 'premium':
            context = f"Premium user {name} asks: {query}\nProvide detailed, expert-level response."
        elif user_type == 'business':
            context = f"Business user {name} asks: {query}\nProvide ROI-focused, actionable response."
        else:
            context = f"User {name} asks: {query}\nProvide helpful, beginner-friendly response."

        return {
            "processed_context": context,
            "user_type": user_type
        }

    conditional_chain = TransformChain(
        input_variables=["name", "query", "user_type"],
        output_variables=["processed_context", "user_type"],
        transform=process_conditional_inputs
    )

    response_prompt = PromptTemplate(
        template="{processed_context}",
        input_variables=["processed_context"]
    )

    response_chain = LLMChain(llm=llm, prompt=response_prompt, output_key="response")

    conditional_sequential = SequentialChain(
        chains=[conditional_chain, response_chain],
        input_variables=["name", "query", "user_type"],
        output_variables=["response", "user_type"],
        verbose=True
    )

    for user_type in ["standard", "premium", "business"]:
        print(f"\n{user_type.upper()} USER:")
        result = conditional_sequential({
            "name": "John",
            "query": "How can I improve my productivity?",
            "user_type": user_type
        })
        print(f"Response: {result['response']}")

if __name__ == "__main__":
    run_multi_input_chain()
