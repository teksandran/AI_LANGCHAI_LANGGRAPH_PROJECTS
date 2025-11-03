"""
23. ValidationChain / GuardrailChain - Validate and filter LLM outputs
"""

from langchain.chains import LLMChain, SequentialChain, TransformChain
from langchain.prompts import PromptTemplate
from langchain_openai import ChatOpenAI
from dotenv import load_dotenv
import re

load_dotenv()

def run_validation_chain():
    """ValidationChain example - validates and filters outputs"""

    llm = ChatOpenAI(temperature=0.7, model="gpt-3.5-turbo")

    print("=== ValidationChain / GuardrailChain Example ===\n")

    # Example 1: Content validation
    print("1. CONTENT LENGTH VALIDATION:\n")

    def validate_length(inputs: dict) -> dict:
        """Validate that output meets length requirements"""
        text = inputs["text"]
        min_words = inputs.get("min_words", 10)
        max_words = inputs.get("max_words", 100)

        word_count = len(text.split())

        if word_count < min_words:
            validation_result = f"FAILED: Too short ({word_count} words, minimum {min_words})"
            is_valid = False
        elif word_count > max_words:
            validation_result = f"FAILED: Too long ({word_count} words, maximum {max_words})"
            is_valid = False
        else:
            validation_result = f"PASSED: {word_count} words (within {min_words}-{max_words} range)"
            is_valid = True

        return {
            "text": text,
            "validation_result": validation_result,
            "is_valid": is_valid,
            "word_count": word_count
        }

    # Create generation chain
    generation_prompt = PromptTemplate(
        template="Write a brief description of {topic}:",
        input_variables=["topic"]
    )
    generation_chain = LLMChain(llm=llm, prompt=generation_prompt, output_key="text")

    # Create validation chain
    validation_chain = TransformChain(
        input_variables=["text", "min_words", "max_words"],
        output_variables=["text", "validation_result", "is_valid", "word_count"],
        transform=validate_length
    )

    # Combine chains
    sequential = SequentialChain(
        chains=[generation_chain, validation_chain],
        input_variables=["topic", "min_words", "max_words"],
        output_variables=["text", "validation_result", "is_valid", "word_count"],
        verbose=True
    )

    result = sequential({
        "topic": "artificial intelligence",
        "min_words": 20,
        "max_words": 50
    })

    print(f"Generated text: {result['text']}")
    print(f"Validation: {result['validation_result']}\n")

    # Example 2: Format validation
    print("\n2. FORMAT VALIDATION (Email):\n")

    def validate_email_format(inputs: dict) -> dict:
        """Validate email format in generated text"""
        text = inputs["text"]
        email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        emails = re.findall(email_pattern, text)

        if emails:
            validation_result = f"PASSED: Found valid email(s): {', '.join(emails)}"
            is_valid = True
        else:
            validation_result = "FAILED: No valid email address found"
            is_valid = False

        return {
            "text": text,
            "validation_result": validation_result,
            "is_valid": is_valid,
            "extracted_emails": emails
        }

    email_prompt = PromptTemplate(
        template="Generate a professional email signature for {name} who works as {role} at {company}:",
        input_variables=["name", "role", "company"]
    )
    email_chain = LLMChain(llm=llm, prompt=email_prompt, output_key="text")

    email_validation = TransformChain(
        input_variables=["text"],
        output_variables=["text", "validation_result", "is_valid", "extracted_emails"],
        transform=validate_email_format
    )

    email_sequential = SequentialChain(
        chains=[email_chain, email_validation],
        input_variables=["name", "role", "company"],
        output_variables=["text", "validation_result", "is_valid", "extracted_emails"],
        verbose=True
    )

    result = email_sequential({
        "name": "John Smith",
        "role": "Senior Developer",
        "company": "TechCorp"
    })

    print(f"Generated signature: {result['text']}")
    print(f"Validation: {result['validation_result']}\n")

    # Example 3: Content safety validation
    print("\n3. CONTENT SAFETY VALIDATION:\n")

    def validate_safety(inputs: dict) -> dict:
        """Check for inappropriate content"""
        text = inputs["text"].lower()

        # Simple blocklist (in production, use advanced content moderation)
        blocked_words = ["violence", "hate", "offensive", "harmful"]
        found_issues = [word for word in blocked_words if word in text]

        if found_issues:
            validation_result = f"FAILED: Found inappropriate content: {', '.join(found_issues)}"
            is_valid = False
            sanitized_text = "[Content filtered]"
        else:
            validation_result = "PASSED: Content is appropriate"
            is_valid = True
            sanitized_text = inputs["text"]

        return {
            "original_text": inputs["text"],
            "sanitized_text": sanitized_text,
            "validation_result": validation_result,
            "is_valid": is_valid
        }

    content_prompt = PromptTemplate(
        template="Write a motivational message about {topic}:",
        input_variables=["topic"]
    )
    content_chain = LLMChain(llm=llm, prompt=content_prompt, output_key="text")

    safety_validation = TransformChain(
        input_variables=["text"],
        output_variables=["original_text", "sanitized_text", "validation_result", "is_valid"],
        transform=validate_safety
    )

    safety_sequential = SequentialChain(
        chains=[content_chain, safety_validation],
        input_variables=["topic"],
        output_variables=["original_text", "sanitized_text", "validation_result", "is_valid"],
        verbose=True
    )

    result = safety_sequential({"topic": "achieving your goals"})
    print(f"Original: {result['original_text']}")
    print(f"Sanitized: {result['sanitized_text']}")
    print(f"Validation: {result['validation_result']}\n")

    # Example 4: JSON format validation
    print("\n4. JSON FORMAT VALIDATION:\n")

    def validate_json_response(inputs: dict) -> dict:
        """Validate JSON structure"""
        import json

        text = inputs["text"]

        try:
            # Try to find JSON in the text
            json_start = text.find('{')
            json_end = text.rfind('}') + 1

            if json_start != -1 and json_end > json_start:
                json_str = text[json_start:json_end]
                parsed = json.loads(json_str)

                validation_result = "PASSED: Valid JSON format"
                is_valid = True
                parsed_data = parsed
            else:
                validation_result = "FAILED: No JSON object found"
                is_valid = False
                parsed_data = None

        except json.JSONDecodeError as e:
            validation_result = f"FAILED: Invalid JSON - {str(e)}"
            is_valid = False
            parsed_data = None

        return {
            "text": text,
            "validation_result": validation_result,
            "is_valid": is_valid,
            "parsed_data": parsed_data
        }

    json_prompt = PromptTemplate(
        template="""Generate a JSON object with information about {subject}.
        Include name, type, and description fields.
        Return only the JSON object:""",
        input_variables=["subject"]
    )
    json_chain = LLMChain(llm=llm, prompt=json_prompt, output_key="text")

    json_validation = TransformChain(
        input_variables=["text"],
        output_variables=["text", "validation_result", "is_valid", "parsed_data"],
        transform=validate_json_response
    )

    json_sequential = SequentialChain(
        chains=[json_chain, json_validation],
        input_variables=["subject"],
        output_variables=["text", "validation_result", "is_valid", "parsed_data"],
        verbose=True
    )

    result = json_sequential({"subject": "Python programming language"})
    print(f"Generated: {result['text']}")
    print(f"Validation: {result['validation_result']}")
    if result['parsed_data']:
        print(f"Parsed data: {result['parsed_data']}")

if __name__ == "__main__":
    run_validation_chain()
