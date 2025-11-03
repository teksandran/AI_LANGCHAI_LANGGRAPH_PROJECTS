"""
Advanced LangChain Prompt Templates
Demonstrates: FewShotPromptTemplate, DynamicPromptTemplate, StructuredPromptTemplate,
              ConditionalPromptTemplate, ExampleSelectorPromptTemplate
"""

from langchain.prompts import (
    PromptTemplate,
    FewShotPromptTemplate,
    ChatPromptTemplate
)
from langchain.prompts.example_selector import (
    LengthBasedExampleSelector,
    SemanticSimilarityExampleSelector
)
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langchain_core.output_parsers import StrOutputParser, JsonOutputParser
from langchain.prompts.base import StringPromptTemplate
from pydantic import BaseModel, Field
from typing import List, Dict, Any
import os
from dotenv import load_dotenv

load_dotenv()

# ============================================================================
# 1. FewShotPromptTemplate - Learning from examples
# ============================================================================

def example_few_shot_prompt():
    """FewShotPromptTemplate for in-context learning"""
    print("\n=== 1. FewShotPromptTemplate Example ===")

    # Define examples
    examples = [
        {
            "question": "What is 2+2?",
            "answer": "2+2 = 4"
        },
        {
            "question": "What is 5*3?",
            "answer": "5*3 = 15"
        },
        {
            "question": "What is 10-7?",
            "answer": "10-7 = 3"
        }
    ]

    # Create example template
    example_template = """
Question: {question}
Answer: {answer}
"""

    example_prompt = PromptTemplate(
        input_variables=["question", "answer"],
        template=example_template
    )

    # Create few-shot prompt
    few_shot_prompt = FewShotPromptTemplate(
        examples=examples,
        example_prompt=example_prompt,
        prefix="You are a math tutor. Here are some examples of how to answer:",
        suffix="Now answer this:\nQuestion: {input}\nAnswer:",
        input_variables=["input"]
    )

    # Format the prompt
    result = few_shot_prompt.format(input="What is 8/2?")
    print(result)


# ============================================================================
# 2. Dynamic FewShot with Length-Based Selector
# ============================================================================

def example_dynamic_few_shot():
    """Dynamic example selection based on length"""
    print("\n=== 2. Dynamic FewShot with Length Selector ===")

    examples = [
        {"word": "happy", "antonym": "sad"},
        {"word": "tall", "antonym": "short"},
        {"word": "hot", "antonym": "cold"},
        {"word": "bright", "antonym": "dark"},
        {"word": "fast", "antonym": "slow"},
        {"word": "big", "antonym": "small"},
    ]

    example_template = "Word: {word}\nAntonym: {antonym}\n"

    example_prompt = PromptTemplate(
        input_variables=["word", "antonym"],
        template=example_template
    )

    # Length-based selector - includes more examples for shorter inputs
    example_selector = LengthBasedExampleSelector(
        examples=examples,
        example_prompt=example_prompt,
        max_length=50  # Adjust based on input length
    )

    dynamic_prompt = FewShotPromptTemplate(
        example_selector=example_selector,
        example_prompt=example_prompt,
        prefix="Give the antonym of each word:\n",
        suffix="Word: {input}\nAntonym:",
        input_variables=["input"]
    )

    # Short input - will include more examples
    print("Short input:")
    print(dynamic_prompt.format(input="good"))

    # Long input - will include fewer examples
    print("\nLong input:")
    print(dynamic_prompt.format(input="enthusiastic and energetic"))


# ============================================================================
# 3. Semantic Similarity Example Selector
# ============================================================================

def example_semantic_selector():
    """Select examples based on semantic similarity"""
    print("\n=== 3. Semantic Similarity Example Selector ===")

    examples = [
        {"input": "I love programming", "output": "positive"},
        {"input": "I hate bugs", "output": "negative"},
        {"input": "Python is amazing", "output": "positive"},
        {"input": "This is frustrating", "output": "negative"},
        {"input": "Great job on the project", "output": "positive"},
        {"input": "The code is terrible", "output": "negative"},
    ]

    # Create embeddings for example selection
    try:
        from langchain.vectorstores import FAISS

        example_selector = SemanticSimilarityExampleSelector.from_examples(
            examples,
            OpenAIEmbeddings(),
            FAISS,
            k=2  # Select 2 most similar examples
        )

        example_template = "Input: {input}\nSentiment: {output}\n"

        example_prompt = PromptTemplate(
            input_variables=["input", "output"],
            template=example_template
        )

        similar_prompt = FewShotPromptTemplate(
            example_selector=example_selector,
            example_prompt=example_prompt,
            prefix="Classify the sentiment:\n",
            suffix="Input: {input}\nSentiment:",
            input_variables=["input"]
        )

        # The selector will choose the most semantically similar examples
        result = similar_prompt.format(input="I'm excited about this new feature")
        print(result)

    except Exception as e:
        print(f"Note: Semantic similarity requires OpenAI API key. Error: {e}")


# ============================================================================
# 4. Structured Output Template
# ============================================================================

def example_structured_prompt():
    """StructuredPromptTemplate for JSON/structured outputs"""
    print("\n=== 4. Structured Output Template Example ===")

    # Define output structure using Pydantic
    class PersonInfo(BaseModel):
        name: str = Field(description="Person's full name")
        age: int = Field(description="Person's age in years")
        occupation: str = Field(description="Person's job or profession")
        hobbies: List[str] = Field(description="List of hobbies")

    # Create parser
    parser = JsonOutputParser(pydantic_object=PersonInfo)

    # Create prompt with format instructions
    prompt = PromptTemplate(
        template="""Extract the following information from the text.

{format_instructions}

Text: {text}

Output:""",
        input_variables=["text"],
        partial_variables={"format_instructions": parser.get_format_instructions()}
    )

    # Create chain
    llm = ChatOpenAI(temperature=0, model="gpt-3.5-turbo")
    chain = prompt | llm | parser

    try:
        result = chain.invoke({
            "text": "John Smith is a 35-year-old software engineer who enjoys hiking, photography, and playing guitar in his free time."
        })
        print("Structured output:")
        print(result)
    except Exception as e:
        print(f"Note: This requires OpenAI API key. Error: {e}")


# ============================================================================
# 5. Conditional Prompt Template
# ============================================================================

class ConditionalPromptTemplate(StringPromptTemplate):
    """Custom conditional prompt that changes based on input"""

    base_template: str
    conditions: Dict[str, str]
    condition_key: str

    def format(self, **kwargs) -> str:
        """Format with conditional logic"""
        condition_value = kwargs.get(self.condition_key, "default")

        # Select template based on condition
        if condition_value in self.conditions:
            template = self.conditions[condition_value]
        else:
            template = self.base_template

        # Remove condition_key from kwargs for formatting
        format_kwargs = {k: v for k, v in kwargs.items() if k != self.condition_key}

        return template.format(**format_kwargs)


def example_conditional_prompt():
    """Conditional prompt that adapts to user type"""
    print("\n=== 5. Conditional Prompt Template Example ===")

    conditional_prompt = ConditionalPromptTemplate(
        input_variables=["user_type", "query"],
        condition_key="user_type",
        base_template="Query: {query}\n\nPlease provide a general answer.",
        conditions={
            "beginner": """Query: {query}

You are teaching a beginner. Use simple language, avoid jargon, and provide step-by-step explanations with examples.

Answer:""",
            "expert": """Query: {query}

You are addressing an expert. Use technical terminology, focus on advanced concepts, and be concise.

Answer:""",
            "child": """Query: {query}

You are explaining to a child. Use very simple words, fun analogies, and make it exciting!

Answer:"""
        }
    )

    # Test different conditions
    for user_type in ["beginner", "expert", "child"]:
        print(f"\n--- User Type: {user_type} ---")
        result = conditional_prompt.format(
            user_type=user_type,
            query="What is recursion?"
        )
        print(result)


# ============================================================================
# 6. MultiPrompt / Router Prompt (Simplified)
# ============================================================================

def example_multi_prompt():
    """Route to different prompts based on input type"""
    print("\n=== 6. MultiPrompt / Router Prompt Example ===")

    # Define specialized prompts
    prompts = {
        "math": PromptTemplate.from_template(
            "You are a math expert. Solve this problem step by step:\n{input}"
        ),
        "coding": PromptTemplate.from_template(
            "You are a programming expert. Write clean, documented code for:\n{input}"
        ),
        "writing": PromptTemplate.from_template(
            "You are a writing expert. Improve this text:\n{input}"
        )
    }

    # Simple routing logic
    def route_prompt(query: str):
        """Route based on keywords"""
        query_lower = query.lower()
        if any(word in query_lower for word in ["calculate", "solve", "equation", "math"]):
            return "math"
        elif any(word in query_lower for word in ["code", "program", "function", "debug"]):
            return "coding"
        elif any(word in query_lower for word in ["write", "essay", "article", "edit"]):
            return "writing"
        return "math"  # default

    # Test routing
    test_queries = [
        "Calculate the area of a circle with radius 5",
        "Write a Python function to sort a list",
        "Improve this sentence: Me go store yesterday"
    ]

    for query in test_queries:
        prompt_type = route_prompt(query)
        prompt = prompts[prompt_type]
        print(f"\nQuery: {query}")
        print(f"Routed to: {prompt_type}")
        print(f"Prompt:\n{prompt.format(input=query)}")


# ============================================================================
# Main execution
# ============================================================================

if __name__ == "__main__":
    print("=" * 80)
    print("ADVANCED LANGCHAIN PROMPT TEMPLATES")
    print("=" * 80)

    # Run examples
    example_few_shot_prompt()
    example_dynamic_few_shot()
    example_semantic_selector()
    example_structured_prompt()
    example_conditional_prompt()
    example_multi_prompt()

    print("\n" + "=" * 80)
    print("All advanced prompt examples completed!")
    print("=" * 80)
