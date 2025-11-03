"""
LangSmith Prompt Management and Versioning

This example demonstrates:
- Creating and managing prompts in LangSmith
- Prompt versioning
- Pulling prompts from LangSmith
- A/B testing different prompt versions
- Prompt templates with variables
"""
import config
from langsmith import Client
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate, PromptTemplate
from langchain import hub
from langsmith import traceable
from datetime import datetime


# Initialize LangSmith client
client = Client()


def create_prompt_in_langsmith():
    """Create and version prompts in LangSmith"""
    print("\n" + "=" * 60)
    print("Creating Prompts in LangSmith")
    print("=" * 60)

    # Note: Prompts are typically created via the LangSmith UI
    # But we can demonstrate using them programmatically

    print("\n📝 Prompt management is done through:")
    print("  1. LangSmith UI (recommended)")
    print("  2. LangChain Hub")
    print("  3. Programmatic creation")

    # Example prompt templates
    prompts = {
        "customer_support_v1": """You are a helpful customer support agent.
Customer Question: {question}

Please provide a clear, friendly, and helpful response.""",

        "customer_support_v2": """You are an empathetic and knowledgeable customer support specialist.

Customer Question: {question}

Guidelines:
- Show empathy and understanding
- Provide clear, step-by-step solutions
- Offer additional help if needed

Response:""",

        "code_reviewer_v1": """Review the following code and provide feedback.

Code:
{code}

Focus on:
- Code quality
- Best practices
- Potential bugs""",

        "summarizer_v1": """Summarize the following text in {num_sentences} sentences.

Text: {text}

Summary:"""
    }

    print("\n✓ Defined prompt templates:")
    for name, template in prompts.items():
        print(f"  - {name}")

    return prompts


@traceable(name="use_prompt_v1")
def use_customer_support_v1(question: str) -> str:
    """Use version 1 of customer support prompt"""
    llm = ChatOpenAI(model="gpt-3.5-turbo", temperature=0.7)

    prompt = ChatPromptTemplate.from_template(
        """You are a helpful customer support agent.
Customer Question: {question}

Please provide a clear, friendly, and helpful response."""
    )

    chain = prompt | llm
    response = chain.invoke({"question": question})
    return response.content


@traceable(name="use_prompt_v2")
def use_customer_support_v2(question: str) -> str:
    """Use version 2 of customer support prompt"""
    llm = ChatOpenAI(model="gpt-3.5-turbo", temperature=0.7)

    prompt = ChatPromptTemplate.from_template(
        """You are an empathetic and knowledgeable customer support specialist.

Customer Question: {question}

Guidelines:
- Show empathy and understanding
- Provide clear, step-by-step solutions
- Offer additional help if needed

Response:"""
    )

    chain = prompt | llm
    response = chain.invoke({"question": question})
    return response.content


def demonstrate_prompt_versioning():
    """Demonstrate A/B testing different prompt versions"""
    print("\n" + "=" * 60)
    print("Prompt Versioning and A/B Testing")
    print("=" * 60)

    test_questions = [
        "My order hasn't arrived yet, what should I do?",
        "How do I reset my password?",
        "I was charged twice for the same order"
    ]

    for question in test_questions:
        print(f"\n{'='*60}")
        print(f"Question: {question}")
        print(f"{'='*60}")

        print("\n📌 Version 1 Response:")
        response_v1 = use_customer_support_v1(question)
        print(f"{response_v1[:200]}...")

        print("\n📌 Version 2 Response:")
        response_v2 = use_customer_support_v2(question)
        print(f"{response_v2[:200]}...")

        print("\n💡 Compare both versions in LangSmith dashboard")


@traceable(name="dynamic_prompt_with_variables")
def use_dynamic_prompt(template_name: str, **kwargs) -> str:
    """Use dynamic prompts with variables"""
    llm = ChatOpenAI(model="gpt-3.5-turbo", temperature=0.5)

    templates = {
        "summarizer": "Summarize the following text in {num_sentences} sentences:\n\n{text}",
        "translator": "Translate the following text to {language}:\n\n{text}",
        "tone_adjuster": "Rewrite the following text in a {tone} tone:\n\n{text}"
    }

    if template_name not in templates:
        raise ValueError(f"Template {template_name} not found")

    prompt = ChatPromptTemplate.from_template(templates[template_name])
    chain = prompt | llm
    response = chain.invoke(kwargs)

    return response.content


def demonstrate_dynamic_prompts():
    """Demonstrate using dynamic prompts"""
    print("\n" + "=" * 60)
    print("Dynamic Prompts with Variables")
    print("=" * 60)

    sample_text = """
    Artificial intelligence is transforming the way we work and live.
    Machine learning algorithms can now perform tasks that were once
    thought to require human intelligence. This technology is being
    applied across various industries including healthcare, finance,
    and transportation.
    """

    # Test different prompt variations
    print("\n📝 Summarizer (3 sentences):")
    result = use_dynamic_prompt("summarizer", num_sentences=3, text=sample_text)
    print(result)

    print("\n📝 Summarizer (1 sentence):")
    result = use_dynamic_prompt("summarizer", num_sentences=1, text=sample_text)
    print(result)

    print("\n📝 Translator (Spanish):")
    result = use_dynamic_prompt("translator", language="Spanish", text="Hello, how are you?")
    print(result)

    print("\n📝 Tone Adjuster (Formal):")
    result = use_dynamic_prompt("tone_adjuster", tone="formal", text="Hey, what's up?")
    print(result)

    print("\n📝 Tone Adjuster (Casual):")
    result = use_dynamic_prompt("tone_adjuster", tone="casual",
                               text="I would like to inquire about your services")
    print(result)


@traceable(name="prompt_with_system_and_user")
def structured_prompt_example(system_role: str, user_query: str) -> str:
    """Example of structured prompts with system and user messages"""
    llm = ChatOpenAI(model="gpt-3.5-turbo", temperature=0.7)

    prompt = ChatPromptTemplate.from_messages([
        ("system", system_role),
        ("user", "{query}")
    ])

    chain = prompt | llm
    response = chain.invoke({"query": user_query})

    return response.content


def demonstrate_structured_prompts():
    """Demonstrate structured prompts"""
    print("\n" + "=" * 60)
    print("Structured Prompts (System + User)")
    print("=" * 60)

    examples = [
        {
            "system": "You are a Python programming expert who explains concepts clearly.",
            "query": "Explain list comprehensions"
        },
        {
            "system": "You are a creative storyteller who writes engaging short stories.",
            "query": "Write a story about a time-traveling cat"
        },
        {
            "system": "You are a data scientist who explains complex topics simply.",
            "query": "What is overfitting in machine learning?"
        }
    ]

    for i, example in enumerate(examples, 1):
        print(f"\n{'='*60}")
        print(f"Example {i}")
        print(f"{'='*60}")
        print(f"System Role: {example['system'][:60]}...")
        print(f"Query: {example['query']}")
        print(f"\nResponse:")

        response = structured_prompt_example(example['system'], example['query'])
        print(response[:300] + "..." if len(response) > 300 else response)


def demonstrate_prompt_composition():
    """Demonstrate composing complex prompts"""
    print("\n" + "=" * 60)
    print("Prompt Composition")
    print("=" * 60)

    @traceable(name="composed_prompt")
    def analyze_with_context(topic: str, context: str, analysis_type: str) -> str:
        llm = ChatOpenAI(model="gpt-3.5-turbo", temperature=0.5)

        # Compose a complex prompt from multiple parts
        base_instruction = "You are an expert analyst."

        analysis_types = {
            "swot": "Perform a SWOT analysis (Strengths, Weaknesses, Opportunities, Threats)",
            "pros_cons": "Analyze the pros and cons",
            "summary": "Provide a comprehensive summary"
        }

        instruction = analysis_types.get(analysis_type, "Analyze")

        prompt = ChatPromptTemplate.from_template(
            """{base_instruction}

{instruction} for the following topic:

Topic: {topic}

Context:
{context}

Analysis:"""
        )

        chain = prompt | llm
        response = chain.invoke({
            "base_instruction": base_instruction,
            "instruction": instruction,
            "topic": topic,
            "context": context
        })

        return response.content

    # Test composed prompts
    topic = "Remote Work"
    context = "Post-pandemic workplace transformation with hybrid models becoming common"

    for analysis_type in ["swot", "pros_cons", "summary"]:
        print(f"\n📊 Analysis Type: {analysis_type.upper()}")
        result = analyze_with_context(topic, context, analysis_type)
        print(result[:250] + "..." if len(result) > 250 else result)


def main():
    """Main execution function"""
    print("=" * 60)
    print("LangSmith Prompt Management Demo")
    print("=" * 60)

    try:
        # Run all demonstrations
        create_prompt_in_langsmith()

        demonstrate_prompt_versioning()

        demonstrate_dynamic_prompts()

        demonstrate_structured_prompts()

        demonstrate_prompt_composition()

        print("\n" + "=" * 60)
        print("✓ All prompt management demos completed!")
        print(f"\nCheck LangSmith dashboard: {config.LANGCHAIN_PROJECT}")
        print("View prompt versions and compare performance")
        print("=" * 60)

    except Exception as e:
        print(f"\n❌ Error: {e}")
        print("Make sure your API keys are set correctly")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
