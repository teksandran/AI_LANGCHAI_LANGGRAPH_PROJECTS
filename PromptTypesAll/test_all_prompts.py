"""
Test file to verify all prompt templates work correctly
Run this to check if everything is set up properly
"""

import os
from dotenv import load_dotenv

def test_imports():
    """Test if all required packages are installed"""
    print("\n" + "=" * 80)
    print("TESTING IMPORTS")
    print("=" * 80)

    packages = [
        "langchain",
        "langchain_openai",
        "langchain_core",
        "langgraph",
        "pydantic",
        "dotenv"
    ]

    all_good = True
    for package in packages:
        try:
            __import__(package)
            print(f"✅ {package}")
        except ImportError as e:
            print(f"❌ {package} - {e}")
            all_good = False

    return all_good


def test_env_setup():
    """Test if environment variables are set"""
    print("\n" + "=" * 80)
    print("TESTING ENVIRONMENT")
    print("=" * 80)

    load_dotenv()

    api_key = os.getenv("OPENAI_API_KEY")
    if api_key:
        print(f"✅ OPENAI_API_KEY is set (starts with: {api_key[:10]}...)")
        return True
    else:
        print("❌ OPENAI_API_KEY not found in .env file")
        print("   Note: Some examples will work without API key")
        return False


def test_basic_prompts():
    """Test basic prompt templates"""
    print("\n" + "=" * 80)
    print("TESTING BASIC PROMPTS")
    print("=" * 80)

    try:
        from langchain.prompts import PromptTemplate, ChatPromptTemplate

        # Test PromptTemplate
        prompt = PromptTemplate.from_template("Hello {name}")
        result = prompt.format(name="World")
        assert "Hello World" == result
        print("✅ PromptTemplate works")

        # Test ChatPromptTemplate
        chat = ChatPromptTemplate.from_messages([
            ("system", "You are {role}"),
            ("human", "{input}")
        ])
        messages = chat.format_messages(role="assistant", input="Hi")
        assert len(messages) == 2
        print("✅ ChatPromptTemplate works")

        return True
    except Exception as e:
        print(f"❌ Basic prompts failed: {e}")
        return False


def test_few_shot():
    """Test few-shot prompts"""
    print("\n" + "=" * 80)
    print("TESTING FEW-SHOT PROMPTS")
    print("=" * 80)

    try:
        from langchain.prompts import FewShotPromptTemplate, PromptTemplate

        examples = [{"word": "big", "antonym": "small"}]
        example_prompt = PromptTemplate(
            input_variables=["word", "antonym"],
            template="Word: {word}\nAntonym: {antonym}"
        )

        few_shot = FewShotPromptTemplate(
            examples=examples,
            example_prompt=example_prompt,
            suffix="Word: {input}\nAntonym:",
            input_variables=["input"]
        )

        result = few_shot.format(input="happy")
        assert "big" in result
        print("✅ FewShotPromptTemplate works")
        return True
    except Exception as e:
        print(f"❌ Few-shot failed: {e}")
        return False


def test_message_templates():
    """Test message-specific templates"""
    print("\n" + "=" * 80)
    print("TESTING MESSAGE TEMPLATES")
    print("=" * 80)

    try:
        from langchain.prompts import (
            HumanMessagePromptTemplate,
            SystemMessagePromptTemplate,
            AIMessagePromptTemplate,
            MessagesPlaceholder
        )
        from langchain_core.messages import HumanMessage, AIMessage

        # Test individual message templates
        human = HumanMessagePromptTemplate.from_template("Question: {q}")
        msg = human.format(q="test")
        print("✅ HumanMessagePromptTemplate works")

        system = SystemMessagePromptTemplate.from_template("Role: {role}")
        msg = system.format(role="assistant")
        print("✅ SystemMessagePromptTemplate works")

        ai = AIMessagePromptTemplate.from_template("Answer: {a}")
        msg = ai.format(a="42")
        print("✅ AIMessagePromptTemplate works")

        # Test MessagesPlaceholder
        from langchain.prompts import ChatPromptTemplate

        prompt = ChatPromptTemplate.from_messages([
            ("system", "System"),
            MessagesPlaceholder("history", optional=True),
            ("human", "{input}")
        ])
        messages = prompt.format_messages(input="test")
        print("✅ MessagesPlaceholder works")

        return True
    except Exception as e:
        print(f"❌ Message templates failed: {e}")
        return False


def test_output_parser():
    """Test output parser binding"""
    print("\n" + "=" * 80)
    print("TESTING OUTPUT PARSERS")
    print("=" * 80)

    try:
        from langchain_core.output_parsers import JsonOutputParser, StrOutputParser
        from langchain.prompts import PromptTemplate
        from pydantic import BaseModel, Field

        # Test StrOutputParser
        parser = StrOutputParser()
        print("✅ StrOutputParser works")

        # Test JsonOutputParser
        class TestModel(BaseModel):
            name: str = Field(description="Name")

        json_parser = JsonOutputParser(pydantic_object=TestModel)
        instructions = json_parser.get_format_instructions()
        assert "json" in instructions.lower()
        print("✅ JsonOutputParser works")

        # Test prompt with parser
        prompt = PromptTemplate(
            template="{format_instructions}\n{query}",
            input_variables=["query"],
            partial_variables={"format_instructions": instructions}
        )
        result = prompt.format(query="test")
        assert "json" in result.lower()
        print("✅ OutputParser-bound prompt works")

        return True
    except Exception as e:
        print(f"❌ Output parser failed: {e}")
        return False


def test_langgraph_imports():
    """Test LangGraph components"""
    print("\n" + "=" * 80)
    print("TESTING LANGGRAPH")
    print("=" * 80)

    try:
        from langgraph.graph import StateGraph, END, START
        from typing import TypedDict

        class State(TypedDict):
            value: str

        graph = StateGraph(State)
        print("✅ StateGraph works")

        from langgraph.checkpoint.memory import MemorySaver
        memory = MemorySaver()
        print("✅ MemorySaver works")

        return True
    except Exception as e:
        print(f"❌ LangGraph failed: {e}")
        return False


def test_lcel():
    """Test LangChain Expression Language"""
    print("\n" + "=" * 80)
    print("TESTING LCEL")
    print("=" * 80)

    try:
        from langchain_core.runnables import RunnablePassthrough, RunnableLambda
        from langchain.prompts import PromptTemplate

        # Create a simple LCEL chain
        prompt = PromptTemplate.from_template("Input: {text}")

        # Test chain composition
        chain = prompt | RunnableLambda(lambda x: x.text)

        print("✅ LCEL chain composition works")
        return True
    except Exception as e:
        print(f"❌ LCEL failed: {e}")
        return False


def run_all_tests():
    """Run all tests"""
    print("\n" + "=" * 80)
    print("LANGCHAIN & LANGGRAPH PROMPT TEMPLATES - TEST SUITE")
    print("=" * 80)

    results = {
        "Imports": test_imports(),
        "Environment": test_env_setup(),
        "Basic Prompts": test_basic_prompts(),
        "Few-Shot": test_few_shot(),
        "Message Templates": test_message_templates(),
        "Output Parsers": test_output_parser(),
        "LangGraph": test_langgraph_imports(),
        "LCEL": test_lcel()
    }

    # Summary
    print("\n" + "=" * 80)
    print("TEST SUMMARY")
    print("=" * 80)

    passed = sum(1 for v in results.values() if v)
    total = len(results)

    for test_name, result in results.items():
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status}: {test_name}")

    print("\n" + "=" * 80)
    print(f"TOTAL: {passed}/{total} tests passed")
    print("=" * 80)

    if passed == total:
        print("\n🎉 All tests passed! You're ready to run the examples.")
        print("\nTry running:")
        print("  python 01_basic_prompts.py")
        print("  python 02_advanced_prompts.py")
        print("  python 07_complete_langgraph_example.py")
    else:
        print("\n⚠️  Some tests failed. Check the error messages above.")
        print("\nTo fix:")
        print("  1. Run: pip install -r requirements.txt")
        print("  2. Create .env file with OPENAI_API_KEY")
        print("  3. Run this test again")

    return passed == total


if __name__ == "__main__":
    success = run_all_tests()
    exit(0 if success else 1)
