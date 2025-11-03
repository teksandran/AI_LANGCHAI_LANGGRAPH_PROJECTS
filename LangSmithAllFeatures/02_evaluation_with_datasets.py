"""
LangSmith Evaluation with Datasets

This example demonstrates:
- Creating datasets in LangSmith
- Running evaluations on datasets
- Custom evaluators
- Comparing different prompts/models
"""
import config
from langsmith import Client
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage
from langsmith.evaluation import evaluate, LangChainStringEvaluator
from langsmith import traceable
from datetime import datetime


# Initialize LangSmith client
client = Client()


def create_qa_dataset():
    """Create a Q&A dataset in LangSmith"""
    dataset_name = f"qa-evaluation-{datetime.now().strftime('%Y%m%d-%H%M%S')}"

    # Sample data for evaluation
    examples = [
        {
            "inputs": {"question": "What is the capital of France?"},
            "outputs": {"answer": "Paris"}
        },
        {
            "inputs": {"question": "What is 2 + 2?"},
            "outputs": {"answer": "4"}
        },
        {
            "inputs": {"question": "Who wrote Romeo and Juliet?"},
            "outputs": {"answer": "William Shakespeare"}
        },
        {
            "inputs": {"question": "What is the largest planet in our solar system?"},
            "outputs": {"answer": "Jupiter"}
        },
        {
            "inputs": {"question": "What is the speed of light?"},
            "outputs": {"answer": "Approximately 299,792,458 meters per second"}
        }
    ]

    # Create dataset
    dataset = client.create_dataset(
        dataset_name=dataset_name,
        description="Q&A evaluation dataset for testing LangSmith features"
    )

    # Add examples to dataset
    for example in examples:
        client.create_example(
            inputs=example["inputs"],
            outputs=example["outputs"],
            dataset_id=dataset.id
        )

    print(f"✓ Created dataset: {dataset_name} with {len(examples)} examples")
    return dataset_name


@traceable(name="qa_agent")
def qa_agent(inputs: dict) -> dict:
    """Simple Q&A agent"""
    llm = ChatOpenAI(model="gpt-3.5-turbo", temperature=0)

    messages = [
        SystemMessage(content="You are a helpful assistant. Answer questions accurately and concisely."),
        HumanMessage(content=inputs["question"])
    ]

    response = llm.invoke(messages)
    return {"answer": response.content}


@traceable(name="qa_agent_with_context")
def qa_agent_with_context(inputs: dict) -> dict:
    """Q&A agent with additional context"""
    llm = ChatOpenAI(model="gpt-3.5-turbo", temperature=0)

    messages = [
        SystemMessage(content="""You are a knowledgeable assistant with expertise in various subjects.
        Provide accurate, well-researched answers. If you're not certain, acknowledge it."""),
        HumanMessage(content=inputs["question"])
    ]

    response = llm.invoke(messages)
    return {"answer": response.content}


def custom_correctness_evaluator(run, example) -> dict:
    """Custom evaluator to check if answer is correct"""
    predicted = run.outputs.get("answer", "").lower().strip()
    expected = example.outputs.get("answer", "").lower().strip()

    # Simple substring matching
    score = 1.0 if expected in predicted or predicted in expected else 0.0

    return {
        "key": "correctness",
        "score": score,
        "comment": f"Expected: {expected}, Got: {predicted}"
    }


def run_evaluation():
    """Run evaluation on the dataset"""
    print("\n" + "=" * 60)
    print("Running LangSmith Evaluation")
    print("=" * 60)

    # Create dataset
    dataset_name = create_qa_dataset()

    # Evaluator using LangChain
    qa_evaluator = LangChainStringEvaluator("qa")

    print("\n📊 Evaluating Q&A Agent (Basic)...")
    results_basic = evaluate(
        qa_agent,
        data=dataset_name,
        evaluators=[custom_correctness_evaluator, qa_evaluator],
        experiment_prefix="qa-agent-basic",
        description="Evaluation of basic Q&A agent"
    )

    print(f"✓ Basic Agent Evaluation Complete")
    print(f"  Dataset: {dataset_name}")

    print("\n📊 Evaluating Q&A Agent (With Context)...")
    results_context = evaluate(
        qa_agent_with_context,
        data=dataset_name,
        evaluators=[custom_correctness_evaluator, qa_evaluator],
        experiment_prefix="qa-agent-context",
        description="Evaluation of Q&A agent with enhanced context"
    )

    print(f"✓ Context Agent Evaluation Complete")

    print("\n" + "=" * 60)
    print("Evaluation Summary")
    print("=" * 60)
    print(f"Dataset: {dataset_name}")
    print(f"Check LangSmith dashboard to compare results!")
    print(f"Project: {config.LANGCHAIN_PROJECT}")
    print("=" * 60)

    return results_basic, results_context


def demonstrate_dataset_operations():
    """Demonstrate various dataset operations"""
    print("\n" + "=" * 60)
    print("Dataset Operations Demo")
    print("=" * 60)

    # List existing datasets
    print("\n📋 Listing datasets...")
    datasets = list(client.list_datasets())
    print(f"Found {len(datasets)} datasets")

    for ds in datasets[:5]:  # Show first 5
        print(f"  - {ds.name} (ID: {ds.id})")

    # Create a new dataset
    dataset_name = f"demo-dataset-{datetime.now().strftime('%Y%m%d-%H%M%S')}"
    dataset = client.create_dataset(
        dataset_name=dataset_name,
        description="Demo dataset for LangSmith operations"
    )

    # Add examples
    examples = [
        {"inputs": {"text": "Hello world"}, "outputs": {"sentiment": "neutral"}},
        {"inputs": {"text": "I love this!"}, "outputs": {"sentiment": "positive"}},
        {"inputs": {"text": "This is terrible"}, "outputs": {"sentiment": "negative"}}
    ]

    for ex in examples:
        client.create_example(
            inputs=ex["inputs"],
            outputs=ex["outputs"],
            dataset_id=dataset.id
        )

    print(f"\n✓ Created dataset: {dataset_name}")
    print(f"  Added {len(examples)} examples")

    # Read examples from dataset
    print(f"\n📖 Reading examples from {dataset_name}...")
    dataset_examples = list(client.list_examples(dataset_id=dataset.id))
    print(f"  Found {len(dataset_examples)} examples")

    for i, ex in enumerate(dataset_examples, 1):
        print(f"  Example {i}: {ex.inputs} -> {ex.outputs}")

    print("\n" + "=" * 60)


def main():
    """Main execution function"""
    print("=" * 60)
    print("LangSmith Evaluation & Datasets Demo")
    print("=" * 60)

    try:
        # Demonstrate dataset operations
        demonstrate_dataset_operations()

        # Run evaluation
        run_evaluation()

    except Exception as e:
        print(f"\n❌ Error: {e}")
        print("Make sure your OpenAI API key is set in the .env file")


if __name__ == "__main__":
    main()
