"""
Main Demo - All Memory Types Showcase
Run this file to see all 20 memory types in action
"""

import sys
from pathlib import Path

# Add current directory to path
sys.path.insert(0, str(Path(__file__).parent))


def print_section(title: str):
    """Print a formatted section header."""
    print("\n" + "=" * 70)
    print(f"  {title}")
    print("=" * 70)


def main():
    """Main demo orchestrator."""

    print("\n" + "🧠 COMPREHENSIVE MEMORY TYPES DEMONSTRATION 🧠".center(70))
    print("=" * 70)
    print("\nThis demo showcases 20 different memory implementations")
    print("for LangChain applications, covering various use cases and patterns.")
    print("=" * 70)

    demos = [
        {
            "number": 1,
            "name": "ConversationBufferMemory",
            "file": "01_ConversationBufferMemory",
            "description": "Stores full conversation history"
        },
        {
            "number": 2,
            "name": "ConversationBufferWindowMemory",
            "file": "02_ConversationBufferWindowMemory",
            "description": "Keeps only last K interactions"
        },
        {
            "number": 3,
            "name": "ConversationTokenBufferMemory",
            "file": "03_ConversationTokenBufferMemory",
            "description": "Manages conversation within token limits"
        },
        {
            "number": 4,
            "name": "ConversationSummaryMemory",
            "file": "04_ConversationSummaryMemory",
            "description": "Creates progressive summaries"
        },
        {
            "number": 5,
            "name": "ConversationSummaryBufferMemory",
            "file": "05_ConversationSummaryBufferMemory",
            "description": "Combines summary and buffer approaches"
        },
        {
            "number": 6,
            "name": "VectorStoreRetrieverMemory",
            "file": "06_VectorStoreRetrieverMemory",
            "description": "Semantic search over past conversations"
        },
        {
            "number": 7,
            "name": "EntityMemory",
            "file": "07_EntityMemory",
            "description": "Tracks entities (people, places, things)"
        },
        {
            "number": 8,
            "name": "CombinedMemory",
            "file": "08_CombinedMemory",
            "description": "Combines multiple memory types"
        },
        {
            "number": 9,
            "name": "ReadOnlySharedMemory",
            "file": "09_ReadOnlySharedMemory",
            "description": "Read-only shared memory for multi-agent systems"
        },
        {
            "number": 10,
            "name": "SequentialMemory",
            "file": "10_SequentialMemory",
            "description": "Tracks sequential workflow steps"
        },
        {
            "number": 11,
            "name": "FileChatMessageHistory",
            "file": "11_FileChatMessageHistory",
            "description": "Persists to JSON files"
        },
        {
            "number": 12,
            "name": "RedisChatMessageHistory",
            "file": "12_RedisChatMessageHistory",
            "description": "High-performance Redis storage"
        },
        {
            "number": 13,
            "name": "PostgresChatMessageHistory",
            "file": "13_PostgresChatMessageHistory",
            "description": "Relational database persistence"
        },
        {
            "number": 14,
            "name": "DynamoDBChatMessageHistory",
            "file": "14_DynamoDBChatMessageHistory",
            "description": "Serverless AWS DynamoDB storage"
        },
        {
            "number": 15,
            "name": "WindowMemory",
            "file": "15_16_17_WindowCheckpointLongTerm",
            "description": "Advanced windowing with overlap"
        },
        {
            "number": 16,
            "name": "CheckpointMemory",
            "file": "15_16_17_WindowCheckpointLongTerm",
            "description": "Save and restore memory states"
        },
        {
            "number": 17,
            "name": "LongTermMemory",
            "file": "15_16_17_WindowCheckpointLongTerm",
            "description": "Persistent long-term semantic storage"
        },
        {
            "number": 18,
            "name": "EpisodicMemory",
            "file": "18_19_20_EpisodicSemanticProcedural",
            "description": "Time-stamped experiences and events"
        },
        {
            "number": 19,
            "name": "SemanticMemory",
            "file": "18_19_20_EpisodicSemanticProcedural",
            "description": "Facts and knowledge without temporal context"
        },
        {
            "number": 20,
            "name": "ProceduralMemory",
            "file": "18_19_20_EpisodicSemanticProcedural",
            "description": "How-to knowledge and learned skills"
        },
    ]

    print("\n📋 AVAILABLE MEMORY TYPES:\n")
    for demo in demos:
        print(f"{demo['number']:2}. {demo['name']:35} - {demo['description']}")

    print("\n" + "=" * 70)
    print("QUICK START OPTIONS")
    print("=" * 70)
    print("\n1. Run all demos sequentially (requires API keys and services)")
    print("2. Run specific demo by number")
    print("3. Run demos by category")
    print("4. Show demo details")
    print("0. Exit")

    while True:
        try:
            choice = input("\nEnter your choice (0-4): ").strip()

            if choice == "0":
                print("\n👋 Goodbye!")
                break

            elif choice == "1":
                print("\n⚠️  Warning: This will run all demos.")
                print("Some demos require external services (Redis, PostgreSQL, AWS).")
                confirm = input("Continue? (yes/no): ").strip().lower()

                if confirm == "yes":
                    run_all_demos(demos)
                else:
                    print("Cancelled.")

            elif choice == "2":
                demo_num = input("Enter demo number (1-20): ").strip()
                try:
                    num = int(demo_num)
                    if 1 <= num <= 20:
                        run_specific_demo(demos[num - 1])
                    else:
                        print("Invalid number. Please enter 1-20.")
                except ValueError:
                    print("Please enter a valid number.")

            elif choice == "3":
                show_categories(demos)

            elif choice == "4":
                show_demo_details(demos)

            else:
                print("Invalid choice. Please enter 0-4.")

        except KeyboardInterrupt:
            print("\n\n👋 Interrupted. Goodbye!")
            break


def run_specific_demo(demo: dict):
    """Run a specific demo."""
    print_section(f"Running Demo {demo['number']}: {demo['name']}")
    print(f"Description: {demo['description']}\n")

    try:
        module = __import__(demo['file'])
        if hasattr(module, 'demo_' + demo['file'].split('_', 1)[1].lower()):
            func = getattr(module, 'demo_' + demo['file'].split('_', 1)[1].lower())
            func()
        else:
            # Run the main of the module
            print(f"Executing {demo['file']}.py...")
            import subprocess
            subprocess.run([sys.executable, f"{demo['file']}.py"])

    except Exception as e:
        print(f"Error running demo: {e}")
        print(f"\nTo run manually: python {demo['file']}.py")


def run_all_demos(demos: list):
    """Run all demos sequentially."""
    print_section("Running All Demos")

    for demo in demos:
        print(f"\n{'─' * 70}")
        print(f"Demo {demo['number']}/20: {demo['name']}")
        print(f"{'─' * 70}")

        try:
            import subprocess
            result = subprocess.run(
                [sys.executable, f"{demo['file']}.py"],
                capture_output=True,
                text=True,
                timeout=30
            )

            if result.returncode == 0:
                print("✅ Success")
            else:
                print(f"⚠️  Completed with warnings/errors")
                if result.stderr:
                    print(f"Error: {result.stderr[:200]}")

        except subprocess.TimeoutExpired:
            print("⏱️  Timeout - Demo took too long")
        except Exception as e:
            print(f"❌ Error: {e}")

        input("\nPress Enter to continue to next demo...")

    print_section("All Demos Completed")


def show_categories(demos: list):
    """Show demos organized by category."""
    print_section("Memory Types by Category")

    categories = {
        "Basic Memory (In-Memory)": [1, 2, 3, 4, 5],
        "Advanced Memory (Vector/Entity)": [6, 7],
        "Composite Memory": [8, 9],
        "Workflow Memory": [10],
        "Persistent Storage": [11, 12, 13, 14],
        "Custom Advanced Memory": [15, 16, 17],
        "Cognitive-Inspired Memory": [18, 19, 20]
    }

    for category, numbers in categories.items():
        print(f"\n{category}:")
        for num in numbers:
            demo = demos[num - 1]
            print(f"  {num:2}. {demo['name']:35} - {demo['description']}")

    cat_choice = input("\nRun all demos in a category? Enter category name (or press Enter to skip): ").strip()

    for category, numbers in categories.items():
        if cat_choice.lower() in category.lower():
            for num in numbers:
                run_specific_demo(demos[num - 1])
                input("\nPress Enter for next demo...")
            break


def show_demo_details(demos: list):
    """Show detailed information about each demo."""
    print_section("Demo Details and Requirements")

    requirements = {
        "1-5": "OpenAI API key only",
        "6": "OpenAI API key + FAISS",
        "7-9": "OpenAI API key",
        "10": "No external dependencies",
        "11": "Local file system",
        "12": "Redis server",
        "13": "PostgreSQL server",
        "14": "AWS credentials + DynamoDB",
        "15-20": "OpenAI API key (optional for some features)"
    }

    print("\n📋 Requirements by Demo:\n")
    for range_str, req in requirements.items():
        print(f"Demos {range_str:8} - {req}")

    print("\n" + "=" * 70)
    print("SETUP GUIDE")
    print("=" * 70)
    print("""
1. Install Python dependencies:
   pip install -r requirements.txt

2. Create .env file with your API keys:
   OPENAI_API_KEY=your_key_here
   REDIS_URL=redis://localhost:6379/0  (for demo 12)
   POSTGRES_CONNECTION_STRING=postgresql://...  (for demo 13)
   AWS credentials (for demo 14)

3. Start external services (if needed):
   - Redis: docker run -d -p 6379:6379 redis
   - PostgreSQL: docker run -d -p 5432:5432 -e POSTGRES_PASSWORD=pwd postgres

4. Run individual demos:
   python 01_ConversationBufferMemory.py
    """)


if __name__ == "__main__":
    print("\n" + "🚀 LangChain Memory Types - Complete Collection 🚀".center(70))
    print("=" * 70)
    main()
