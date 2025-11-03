"""
SequentialMemory - Custom memory for sequential/chained operations
Tracks state across sequential steps in a workflow
"""

from typing import Dict, List, Any
from langchain.memory.chat_memory import BaseChatMemory
from langchain.schema import BaseMessage, HumanMessage, AIMessage
from langchain_openai import ChatOpenAI
from langchain.chains import LLMChain
from langchain.prompts import PromptTemplate
import os
from dotenv import load_dotenv

load_dotenv()

class SequentialMemory(BaseChatMemory):
    """
    Custom memory for sequential processing.
    Tracks steps in a multi-stage workflow.
    """

    steps: List[Dict[str, Any]] = []
    current_step: int = 0
    memory_key: str = "sequential_history"

    @property
    def memory_variables(self) -> List[str]:
        return [self.memory_key]

    def load_memory_variables(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Load memory variables for the current step."""
        # Format the sequential history
        history = self._format_history()
        return {self.memory_key: history}

    def _format_history(self) -> str:
        """Format the sequential steps as a readable history."""
        if not self.steps:
            return "No steps completed yet."

        formatted = f"Sequential Process (Step {self.current_step}/{len(self.steps)}):\n\n"

        for i, step in enumerate(self.steps, 1):
            status = "✓ COMPLETED" if i < self.current_step else "→ CURRENT" if i == self.current_step else "○ PENDING"
            formatted += f"Step {i} [{status}]: {step['name']}\n"

            if i <= self.current_step and 'result' in step:
                formatted += f"Result: {step['result']}\n"

            formatted += "\n"

        return formatted

    def save_context(self, inputs: Dict[str, Any], outputs: Dict[str, Any]) -> None:
        """Save a step's context."""
        step_name = inputs.get("step_name", f"Step {self.current_step + 1}")
        step_result = outputs.get("output", "")

        if self.current_step < len(self.steps):
            self.steps[self.current_step]['result'] = step_result
        else:
            self.steps.append({
                'name': step_name,
                'result': step_result,
                'input': inputs.get("input", "")
            })

        self.current_step += 1

    def add_step(self, step_name: str, description: str = "") -> None:
        """Add a new step to the sequence."""
        self.steps.append({
            'name': step_name,
            'description': description,
            'result': None
        })

    def reset(self) -> None:
        """Reset the sequential memory."""
        self.steps = []
        self.current_step = 0

    def clear(self) -> None:
        """Clear the memory."""
        self.reset()


def demo_sequential_memory():
    """
    Demonstrate SequentialMemory for multi-step workflows.
    Best for: Data pipelines, multi-stage processing, workflow tracking
    Limitations: Linear flow only, not for parallel operations
    """

    llm = ChatOpenAI(temperature=0.7, model="gpt-3.5-turbo")

    print("=" * 60)
    print("BASIC SEQUENTIAL MEMORY")
    print("=" * 60)

    memory = SequentialMemory()

    # Define a multi-step data processing workflow
    steps = [
        "Data Collection",
        "Data Cleaning",
        "Feature Engineering",
        "Model Training",
        "Model Evaluation"
    ]

    print("📋 Setting up sequential workflow:")
    for step in steps:
        memory.add_step(step)
        print(f"  ○ {step}")

    print("\n" + "=" * 60)
    print("EXECUTING SEQUENTIAL STEPS")
    print("=" * 60)

    # Simulate executing each step
    step_results = [
        ("Data Collection", "Collected 100,000 records from database"),
        ("Data Cleaning", "Removed 5,000 duplicates, handled missing values"),
        ("Feature Engineering", "Created 15 new features from raw data"),
        ("Model Training", "Trained Random Forest model, accuracy: 85%"),
        ("Model Evaluation", "Validation accuracy: 83%, Test accuracy: 82%")
    ]

    for step_name, result in step_results:
        memory.save_context(
            {"step_name": step_name, "input": f"Execute {step_name}"},
            {"output": result}
        )

        # Show current state
        print(f"\n{'='*60}")
        print(f"Completed: {step_name}")
        print(f"Result: {result}")
        print(f"\n📊 Current Workflow State:")
        print(memory.load_memory_variables({})["sequential_history"])

    print("\n" + "=" * 60)
    print("SEQUENTIAL MEMORY WITH LLM CHAIN")
    print("=" * 60)

    # Create a new sequential workflow with LLM
    workflow_memory = SequentialMemory()

    # Define article writing workflow
    article_steps = [
        ("Research Topic", "Research about artificial intelligence"),
        ("Create Outline", "Create article structure"),
        ("Write Introduction", "Write engaging introduction"),
        ("Write Body", "Write detailed content"),
        ("Write Conclusion", "Summarize key points")
    ]

    for step_name, _ in article_steps:
        workflow_memory.add_step(step_name)

    print("📝 Article Writing Workflow Initialized")

    # Execute steps with LLM
    prompt = PromptTemplate(
        input_variables=["sequential_history", "current_task"],
        template="""You are executing a sequential workflow.

{sequential_history}

Current Task: {current_task}

Complete this task:"""
    )

    chain = LLMChain(llm=llm, prompt=prompt)

    for step_name, task in article_steps[:3]:  # Execute first 3 steps
        print(f"\n{'='*60}")
        print(f"🔄 Executing: {step_name}")

        result = chain.predict(
            sequential_history=workflow_memory.load_memory_variables({})["sequential_history"],
            current_task=task
        )

        workflow_memory.save_context(
            {"step_name": step_name, "input": task},
            {"output": result[:150] + "..."}  # Truncate for display
        )

        print(f"✓ Completed: {step_name}")
        print(f"Result preview: {result[:100]}...")

    # Show final workflow state
    print(f"\n{'='*60}")
    print("FINAL WORKFLOW STATE")
    print("=" * 60)
    print(workflow_memory.load_memory_variables({})["sequential_history"])

    print("\n" + "=" * 60)
    print("USE CASE: ETL PIPELINE")
    print("=" * 60)

    etl_memory = SequentialMemory()

    # ETL Pipeline steps
    etl_steps = [
        ("Extract", "Extracting data from source systems", "Extracted 50,000 customer records from PostgreSQL"),
        ("Transform", "Applying business rules and transformations", "Applied 12 transformation rules, enriched data with external API"),
        ("Validate", "Validating data quality", "Validation passed: 98.5% data quality score"),
        ("Load", "Loading data to data warehouse", "Loaded 49,250 records to Snowflake warehouse"),
        ("Index", "Creating indexes for query optimization", "Created 5 indexes on key columns"),
    ]

    for step_name, desc, result in etl_steps:
        etl_memory.add_step(step_name, desc)
        etl_memory.save_context(
            {"step_name": step_name, "input": desc},
            {"output": result}
        )

    print("🔄 ETL Pipeline Execution:")
    print(etl_memory.load_memory_variables({})["sequential_history"])

    print("\n" + "=" * 60)
    print("SEQUENTIAL MEMORY BENEFITS")
    print("=" * 60)
    print("✓ Tracks progress through multi-step workflows")
    print("✓ Maintains context from previous steps")
    print("✓ Clear visualization of workflow state")
    print("✓ Useful for pipelines, ETL, and staged processing")
    print("✓ Easy to debug and monitor progress")

    print("\n" + "=" * 60)
    print("MEMORY STATISTICS")
    print("=" * 60)
    print(f"Total steps: {len(workflow_memory.steps)}")
    print(f"Completed steps: {workflow_memory.current_step}")
    print(f"Remaining steps: {len(workflow_memory.steps) - workflow_memory.current_step}")

if __name__ == "__main__":
    print("\n" + "➡️  SequentialMemory Demo ➡️".center(60))
    print("=" * 60)
    demo_sequential_memory()
    print("\n✅ Demo completed successfully!")
