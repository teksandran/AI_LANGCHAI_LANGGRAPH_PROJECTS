"""
21. TransformChain - Transform input data before passing to next chain
"""

from langchain.chains import TransformChain, LLMChain, SequentialChain
from langchain.prompts import PromptTemplate
from langchain_openai import ChatOpenAI
from dotenv import load_dotenv

load_dotenv()

def run_transform_chain():
    """TransformChain example - preprocesses data before LLM processing"""

    llm = ChatOpenAI(temperature=0.7, model="gpt-3.5-turbo")

    print("=== TransformChain Example ===\n")

    # Example 1: Text transformation
    def transform_text(inputs: dict) -> dict:
        """Transform function to clean and prepare text"""
        text = inputs["text"]
        # Clean the text: remove extra spaces, convert to lowercase
        cleaned_text = " ".join(text.lower().split())
        # Count words
        word_count = len(cleaned_text.split())
        return {
            "cleaned_text": cleaned_text,
            "word_count": word_count
        }

    transform_chain = TransformChain(
        input_variables=["text"],
        output_variables=["cleaned_text", "word_count"],
        transform=transform_text
    )

    # Create an LLM chain that uses the transformed data
    summary_prompt = PromptTemplate(
        input_variables=["cleaned_text", "word_count"],
        template="""Summarize the following text (which has {word_count} words):

        {cleaned_text}

        Summary:"""
    )

    summary_chain = LLMChain(llm=llm, prompt=summary_prompt, output_key="summary")

    # Combine chains
    sequential_chain = SequentialChain(
        chains=[transform_chain, summary_chain],
        input_variables=["text"],
        output_variables=["cleaned_text", "word_count", "summary"],
        verbose=True
    )

    messy_text = "  This   is   a   MESSY    text   with   irregular    SPACING   and   CAPITALIZATION.   It needs   to  be   CLEANED   before   processing.  "

    print("Original text:", messy_text)
    result = sequential_chain({"text": messy_text})
    print(f"\nCleaned text: {result['cleaned_text']}")
    print(f"Word count: {result['word_count']}")
    print(f"Summary: {result['summary']}\n")

    # Example 2: Data extraction and transformation
    print("\n" + "="*70)
    print("Example 2: Extract and transform structured data\n")

    def extract_contact_info(inputs: dict) -> dict:
        """Extract structured information from text"""
        text = inputs["raw_data"]
        # Simple extraction (in real use, you'd use regex or NLP)
        lines = text.split('\n')
        extracted = {
            "name": "",
            "email": "",
            "phone": ""
        }

        for line in lines:
            line = line.strip()
            if "name:" in line.lower():
                extracted["name"] = line.split(":", 1)[1].strip()
            elif "email:" in line.lower():
                extracted["email"] = line.split(":", 1)[1].strip()
            elif "phone:" in line.lower():
                extracted["phone"] = line.split(":", 1)[1].strip()

        return extracted

    extraction_chain = TransformChain(
        input_variables=["raw_data"],
        output_variables=["name", "email", "phone"],
        transform=extract_contact_info
    )

    format_prompt = PromptTemplate(
        input_variables=["name", "email", "phone"],
        template="""Create a professional email greeting for this contact:

        Name: {name}
        Email: {email}
        Phone: {phone}

        Professional greeting:"""
    )

    format_chain = LLMChain(llm=llm, prompt=format_prompt, output_key="greeting")

    contact_sequential = SequentialChain(
        chains=[extraction_chain, format_chain],
        input_variables=["raw_data"],
        output_variables=["name", "email", "phone", "greeting"],
        verbose=True
    )

    raw_contact = """
    Name: John Smith
    Email: john.smith@example.com
    Phone: (555) 123-4567
    """

    result = contact_sequential({"raw_data": raw_contact})
    print(f"Extracted name: {result['name']}")
    print(f"Extracted email: {result['email']}")
    print(f"Extracted phone: {result['phone']}")
    print(f"Generated greeting: {result['greeting']}")

    # Example 3: Mathematical transformation
    print("\n" + "="*70)
    print("Example 3: Mathematical transformation\n")

    def calculate_stats(inputs: dict) -> dict:
        """Calculate statistics from numbers"""
        numbers = inputs["numbers"]
        num_list = [float(n.strip()) for n in numbers.split(",")]

        return {
            "count": len(num_list),
            "sum": sum(num_list),
            "average": sum(num_list) / len(num_list),
            "max": max(num_list),
            "min": min(num_list)
        }

    stats_chain = TransformChain(
        input_variables=["numbers"],
        output_variables=["count", "sum", "average", "max", "min"],
        transform=calculate_stats
    )

    analysis_prompt = PromptTemplate(
        input_variables=["count", "sum", "average", "max", "min"],
        template="""Provide an analysis of these statistics:

        Count: {count}
        Sum: {sum}
        Average: {average}
        Maximum: {max}
        Minimum: {min}

        Analysis:"""
    )

    analysis_chain = LLMChain(llm=llm, prompt=analysis_prompt, output_key="analysis")

    stats_sequential = SequentialChain(
        chains=[stats_chain, analysis_chain],
        input_variables=["numbers"],
        output_variables=["count", "sum", "average", "max", "min", "analysis"],
        verbose=True
    )

    numbers = "10, 25, 30, 15, 40, 35, 20"
    result = stats_sequential({"numbers": numbers})
    print(f"Numbers: {numbers}")
    print(f"Analysis: {result['analysis']}")

if __name__ == "__main__":
    run_transform_chain()
