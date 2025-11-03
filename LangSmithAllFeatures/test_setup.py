"""
Setup Test Script

Run this script to verify that everything is configured correctly
before running the main examples.
"""
import sys
import os

# Set UTF-8 encoding for Windows console
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')


def test_python_version():
    """Test Python version"""
    print("Testing Python version...", end=" ")
    version = sys.version_info
    if version.major == 3 and version.minor >= 8:
        print(f"✅ Python {version.major}.{version.minor}.{version.micro}")
        return True
    else:
        print(f"❌ Python {version.major}.{version.minor}.{version.micro}")
        print("   Required: Python 3.8 or higher")
        return False


def test_imports():
    """Test that all required packages can be imported"""
    print("\nTesting package imports...")

    packages = {
        "langchain": "langchain",
        "langchain_openai": "langchain-openai",
        "langchain_core": "langchain-core",
        "langgraph": "langgraph",
        "langsmith": "langsmith",
        "dotenv": "python-dotenv",
        "pydantic": "pydantic"
    }

    all_ok = True
    for module, package_name in packages.items():
        try:
            __import__(module)
            print(f"  ✅ {package_name}")
        except ImportError:
            print(f"  ❌ {package_name} - Run: pip install {package_name}")
            all_ok = False

    return all_ok


def test_env_file():
    """Test that .env file exists and has required keys"""
    print("\nTesting .env configuration...")

    env_path = os.path.join(os.path.dirname(__file__), ".env")

    if not os.path.exists(env_path):
        print("  ❌ .env file not found")
        return False

    print("  ✅ .env file exists")

    # Read and check keys
    with open(env_path, 'r') as f:
        content = f.read()

    required_keys = [
        "LANGSMITH_API_KEY",
        "OPENAI_API_KEY",
        "LANGCHAIN_TRACING_V2"
    ]

    all_ok = True
    for key in required_keys:
        if key in content:
            # Check if it has a value
            if f"{key}=" in content:
                value = content.split(f"{key}=")[1].split('\n')[0].strip()
                if value and value != "your_key_here" and value != "your_openai_api_key_here":
                    print(f"  ✅ {key} is set")
                else:
                    print(f"  ⚠️  {key} is empty or placeholder")
                    all_ok = False
        else:
            print(f"  ❌ {key} not found in .env")
            all_ok = False

    return all_ok


def test_config():
    """Test that config.py loads correctly"""
    print("\nTesting config.py...")

    try:
        import config
        print("  ✅ config.py loads successfully")

        # Check required variables
        if hasattr(config, 'LANGSMITH_API_KEY'):
            print("  ✅ LANGSMITH_API_KEY accessible")
        else:
            print("  ❌ LANGSMITH_API_KEY not accessible")
            return False

        if hasattr(config, 'OPENAI_API_KEY'):
            print("  ✅ OPENAI_API_KEY accessible")
        else:
            print("  ⚠️  OPENAI_API_KEY not accessible (may be okay if set differently)")

        return True
    except Exception as e:
        print(f"  ❌ Error loading config: {e}")
        return False


def test_langsmith_connection():
    """Test connection to LangSmith"""
    print("\nTesting LangSmith connection...")

    try:
        import config
        from langsmith import Client

        client = Client()

        # Try to list datasets (simple API call)
        datasets = list(client.list_datasets(limit=1))
        print("  ✅ Connected to LangSmith successfully")
        print(f"  ✅ Project: {config.LANGCHAIN_PROJECT}")
        return True
    except Exception as e:
        print(f"  ❌ LangSmith connection failed: {e}")
        print("     Check your LANGSMITH_API_KEY")
        return False


def test_openai_connection():
    """Test connection to OpenAI"""
    print("\nTesting OpenAI connection...")

    try:
        from langchain_openai import ChatOpenAI

        # Try to initialize (doesn't make API call)
        llm = ChatOpenAI(model="gpt-3.5-turbo", temperature=0)
        print("  ✅ OpenAI client initialized")

        # Optional: Try a simple call (commented out to save API credits)
        # response = llm.invoke("Hello")
        # print("  ✅ OpenAI API call successful")

        return True
    except Exception as e:
        print(f"  ⚠️  OpenAI initialization failed: {e}")
        print("     Check your OPENAI_API_KEY")
        return False


def print_summary(results):
    """Print summary of all tests"""
    print("\n" + "="*60)
    print("SETUP TEST SUMMARY")
    print("="*60)

    all_passed = all(results.values())

    for test_name, passed in results.items():
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"{status} - {test_name}")

    print("="*60)

    if all_passed:
        print("\n🎉 All tests passed! You're ready to run the examples.")
        print("\nNext steps:")
        print("  1. Read QUICKSTART.md")
        print("  2. Run: python 07_complete_example.py")
        print("  3. View dashboard at: https://smith.langchain.com")
    else:
        print("\n⚠️  Some tests failed. Please fix the issues above.")
        print("\nCommon fixes:")
        print("  • Install packages: pip install -r requirements.txt")
        print("  • Check API keys in .env file")
        print("  • Ensure .env is in the same directory as this script")

    print("="*60 + "\n")


def main():
    """Run all tests"""
    print("="*60)
    print("LANGSMITH SETUP TEST")
    print("="*60)
    print("This script verifies your environment is configured correctly\n")

    results = {}

    # Run all tests
    results["Python Version"] = test_python_version()
    results["Package Imports"] = test_imports()
    results["Environment File"] = test_env_file()
    results["Config Module"] = test_config()
    results["LangSmith Connection"] = test_langsmith_connection()
    results["OpenAI Connection"] = test_openai_connection()

    # Print summary
    print_summary(results)

    # Return exit code
    return 0 if all(results.values()) else 1


if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)
