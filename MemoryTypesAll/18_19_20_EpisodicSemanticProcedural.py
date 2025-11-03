"""
Cognitive-Inspired Memory Types:
18. EpisodicMemory - Time-stamped experiences and events
19. SemanticMemory - Facts and knowledge without temporal context
20. ProceduralMemory - How-to knowledge and learned skills
"""

from typing import Dict, List, Any, Optional
from langchain.memory.chat_memory import BaseChatMemory
from langchain.schema import BaseMessage, HumanMessage, AIMessage
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langchain.vectorstores import FAISS
from datetime import datetime, timedelta
import json
from pathlib import Path
from collections import defaultdict
import os
from dotenv import load_dotenv

load_dotenv()


# ============================================================================
# 18. EpisodicMemory - Time-stamped experiences and events
# ============================================================================

class EpisodicMemory(BaseChatMemory):
    """
    Episodic memory stores time-stamped experiences.
    Similar to human autobiographical memory - remembers 'when' things happened.
    """

    episodes: List[Dict[str, Any]] = []
    memory_key: str = "episodic_context"
    max_episodes: int = 50
    recency_weight: float = 0.7  # Weight for recent episodes

    @property
    def memory_variables(self) -> List[str]:
        return [self.memory_key]

    def load_memory_variables(self, inputs: Dict[str, Any]) -> Dict[str, str]:
        """Load relevant episodic memories."""
        if not self.episodes:
            return {self.memory_key: ""}

        # Get recent episodes (last 5)
        recent_episodes = self.episodes[-5:]

        formatted = "Recent Experiences:\n"
        for episode in recent_episodes:
            timestamp = episode["timestamp"]
            formatted += f"\n[{timestamp}]\n"
            formatted += f"User: {episode['input']}\n"
            formatted += f"AI: {episode['output']}\n"

        return {self.memory_key: formatted}

    def save_context(self, inputs: Dict[str, Any], outputs: Dict[str, Any]) -> None:
        """Save an episode with timestamp."""
        episode = {
            "timestamp": datetime.now().isoformat(),
            "input": inputs.get("input", ""),
            "output": outputs.get("output", ""),
            "context": inputs.get("context", {}),
        }

        self.episodes.append(episode)

        # Limit memory size
        if len(self.episodes) > self.max_episodes:
            self.episodes = self.episodes[-self.max_episodes:]

    def get_episodes_by_time_range(
        self,
        start_time: datetime,
        end_time: datetime
    ) -> List[Dict]:
        """Retrieve episodes within a time range."""
        filtered = []
        for episode in self.episodes:
            ep_time = datetime.fromisoformat(episode["timestamp"])
            if start_time <= ep_time <= end_time:
                filtered.append(episode)
        return filtered

    def get_recent_episodes(self, count: int = 5) -> List[Dict]:
        """Get the most recent episodes."""
        return self.episodes[-count:]

    def search_episodes_by_content(self, query: str) -> List[Dict]:
        """Search episodes by content."""
        results = []
        query_lower = query.lower()
        for episode in self.episodes:
            if (query_lower in episode["input"].lower() or
                query_lower in episode["output"].lower()):
                results.append(episode)
        return results

    def clear(self) -> None:
        """Clear all episodes."""
        self.episodes = []


# ============================================================================
# 19. SemanticMemory - Facts and knowledge without temporal context
# ============================================================================

class SemanticMemory(BaseChatMemory):
    """
    Semantic memory stores facts and knowledge.
    Similar to human general knowledge - knows facts without remembering when learned.
    """

    facts: Dict[str, Any] = {}
    categories: Dict[str, List[str]] = {}
    vectorstore: Optional[Any] = None
    embeddings: Optional[Any] = None
    memory_key: str = "semantic_knowledge"

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        if self.embeddings is None:
            self.embeddings = OpenAIEmbeddings()
        self.facts = {}
        self.categories = defaultdict(list)

    @property
    def memory_variables(self) -> List[str]:
        return [self.memory_key]

    def load_memory_variables(self, inputs: Dict[str, Any]) -> Dict[str, str]:
        """Load relevant semantic knowledge."""
        current_input = inputs.get("input", "")

        if not self.facts:
            return {self.memory_key: ""}

        # Search for relevant facts
        relevant_facts = self._find_relevant_facts(current_input)

        if relevant_facts:
            formatted = "Relevant Knowledge:\n"
            for category, fact in relevant_facts[:5]:
                formatted += f"- [{category}] {fact}\n"
            return {self.memory_key: formatted}

        return {self.memory_key: ""}

    def save_context(self, inputs: Dict[str, Any], outputs: Dict[str, Any]) -> None:
        """Extract and save factual knowledge."""
        # In a real implementation, you'd use NLP to extract facts
        # For demo, we'll store key information
        input_str = inputs.get("input", "")
        output_str = outputs.get("output", "")
        category = inputs.get("category", "general")

        # Generate fact ID
        fact_id = f"fact_{len(self.facts)}"

        # Store fact
        self.facts[fact_id] = {
            "content": output_str,
            "category": category,
            "related_query": input_str
        }

        # Add to category
        self.categories[category].append(fact_id)

    def add_fact(self, fact: str, category: str = "general") -> None:
        """Explicitly add a fact to semantic memory."""
        fact_id = f"fact_{len(self.facts)}"
        self.facts[fact_id] = {
            "content": fact,
            "category": category,
            "related_query": ""
        }
        self.categories[category].append(fact_id)

    def get_facts_by_category(self, category: str) -> List[str]:
        """Get all facts in a category."""
        fact_ids = self.categories.get(category, [])
        return [self.facts[fid]["content"] for fid in fact_ids if fid in self.facts]

    def _find_relevant_facts(self, query: str) -> List[tuple]:
        """Find facts relevant to query."""
        query_lower = query.lower()
        relevant = []

        for fact_id, fact_data in self.facts.items():
            content = fact_data["content"].lower()
            category = fact_data["category"]

            # Simple keyword matching (could use embeddings for better results)
            if any(word in content for word in query_lower.split()):
                relevant.append((category, fact_data["content"]))

        return relevant

    def clear(self) -> None:
        """Clear all semantic knowledge."""
        self.facts = {}
        self.categories = defaultdict(list)


# ============================================================================
# 20. ProceduralMemory - How-to knowledge and learned skills
# ============================================================================

class ProceduralMemory(BaseChatMemory):
    """
    Procedural memory stores how-to knowledge.
    Similar to human skill memory - knows how to do things.
    """

    procedures: Dict[str, Dict[str, Any]] = {}
    memory_key: str = "procedural_knowledge"
    execution_history: List[Dict] = []

    @property
    def memory_variables(self) -> List[str]:
        return [self.memory_key]

    def load_memory_variables(self, inputs: Dict[str, Any]) -> Dict[str, str]:
        """Load relevant procedures."""
        current_input = inputs.get("input", "")

        if not self.procedures:
            return {self.memory_key: ""}

        # Find relevant procedures
        relevant = self._find_relevant_procedures(current_input)

        if relevant:
            formatted = "Known Procedures:\n"
            for proc_name, proc_data in relevant[:3]:
                formatted += f"\n{proc_name}:\n"
                for i, step in enumerate(proc_data["steps"], 1):
                    formatted += f"  {i}. {step}\n"
            return {self.memory_key: formatted}

        return {self.memory_key: ""}

    def save_context(self, inputs: Dict[str, Any], outputs: Dict[str, Any]) -> None:
        """Learn a procedure from context."""
        # In real implementation, extract procedures from conversation
        pass

    def add_procedure(
        self,
        name: str,
        steps: List[str],
        category: str = "general",
        prerequisites: List[str] = None
    ) -> None:
        """Add a procedure to memory."""
        self.procedures[name] = {
            "steps": steps,
            "category": category,
            "prerequisites": prerequisites or [],
            "success_count": 0,
            "failure_count": 0
        }

    def execute_procedure(self, name: str, context: Dict = None) -> Dict:
        """Simulate executing a procedure."""
        if name not in self.procedures:
            return {"success": False, "error": "Procedure not found"}

        procedure = self.procedures[name]

        # Check prerequisites
        for prereq in procedure["prerequisites"]:
            if prereq not in self.procedures:
                return {"success": False, "error": f"Missing prerequisite: {prereq}"}

        # Record execution
        execution = {
            "procedure": name,
            "timestamp": datetime.now().isoformat(),
            "context": context or {},
            "steps_completed": len(procedure["steps"])
        }

        self.execution_history.append(execution)

        return {
            "success": True,
            "steps": procedure["steps"],
            "execution": execution
        }

    def get_procedure(self, name: str) -> Optional[Dict]:
        """Get a specific procedure."""
        return self.procedures.get(name)

    def get_procedures_by_category(self, category: str) -> Dict[str, Dict]:
        """Get all procedures in a category."""
        return {
            name: proc
            for name, proc in self.procedures.items()
            if proc["category"] == category
        }

    def _find_relevant_procedures(self, query: str) -> List[tuple]:
        """Find procedures relevant to query."""
        query_lower = query.lower()
        relevant = []

        for name, proc_data in self.procedures.items():
            if query_lower in name.lower():
                relevant.append((name, proc_data))

        return relevant

    def clear(self) -> None:
        """Clear all procedures."""
        self.procedures = {}
        self.execution_history = []


# ============================================================================
# Demo Functions
# ============================================================================

def demo_episodic_memory():
    """Demo EpisodicMemory."""
    print("\n" + "=" * 60)
    print("EPISODIC MEMORY - Time-Stamped Experiences")
    print("=" * 60)

    memory = EpisodicMemory()

    # Add episodes over "time"
    episodes = [
        ("I went to the store today", "That's great! What did you buy?"),
        ("I bought milk and bread", "Good essentials!"),
        ("Then I went to the gym", "Exercise is important!"),
        ("I did 30 minutes of cardio", "Great workout!"),
    ]

    print("\n📅 Recording episodes:")
    for user_msg, ai_msg in episodes:
        memory.save_context({"input": user_msg}, {"output": ai_msg})
        print(f"✓ {user_msg}")

    # Retrieve recent episodes
    print("\n" + "=" * 60)
    print("RETRIEVING RECENT EXPERIENCES")
    print("=" * 60)

    recent = memory.get_recent_episodes(3)
    for i, episode in enumerate(recent, 1):
        print(f"\nEpisode {i} [{episode['timestamp']}]:")
        print(f"  User: {episode['input']}")
        print(f"  AI: {episode['output']}")

    # Search by content
    print("\n🔍 Searching for 'gym':")
    gym_episodes = memory.search_episodes_by_content("gym")
    for ep in gym_episodes:
        print(f"  Found: {ep['input']}")


def demo_semantic_memory():
    """Demo SemanticMemory."""
    print("\n" + "=" * 60)
    print("SEMANTIC MEMORY - Facts and Knowledge")
    print("=" * 60)

    memory = SemanticMemory()

    # Add facts by category
    facts = [
        ("Python is a high-level programming language", "programming"),
        ("Machine learning is a subset of AI", "ai"),
        ("PostgreSQL is a relational database", "database"),
        ("REST APIs use HTTP methods", "programming"),
        ("Neural networks mimic brain structure", "ai"),
    ]

    print("\n📚 Adding facts:")
    for fact, category in facts:
        memory.add_fact(fact, category)
        print(f"✓ [{category}] {fact}")

    # Retrieve by category
    print("\n" + "=" * 60)
    print("FACTS BY CATEGORY")
    print("=" * 60)

    for category in ["programming", "ai", "database"]:
        category_facts = memory.get_facts_by_category(category)
        print(f"\n{category.upper()}:")
        for fact in category_facts:
            print(f"  - {fact}")

    # Search facts
    print("\n🔍 Searching for 'programming':")
    context = memory.load_memory_variables({"input": "tell me about programming"})
    print(context["semantic_knowledge"])


def demo_procedural_memory():
    """Demo ProceduralMemory."""
    print("\n" + "=" * 60)
    print("PROCEDURAL MEMORY - How-To Knowledge")
    print("=" * 60)

    memory = ProceduralMemory()

    # Add procedures
    memory.add_procedure(
        name="Deploy Web Application",
        steps=[
            "Run tests to ensure code quality",
            "Build Docker image",
            "Push image to container registry",
            "Update Kubernetes deployment",
            "Verify deployment health",
        ],
        category="devops"
    )

    memory.add_procedure(
        name="Debug Python Error",
        steps=[
            "Read error message carefully",
            "Check stack trace for line number",
            "Add print statements or use debugger",
            "Identify the root cause",
            "Fix the issue and test",
        ],
        category="programming"
    )

    memory.add_procedure(
        name="Train ML Model",
        steps=[
            "Prepare and clean dataset",
            "Split data into train/test sets",
            "Choose appropriate algorithm",
            "Train model with training data",
            "Evaluate on test set",
            "Tune hyperparameters if needed",
        ],
        category="machine_learning",
        prerequisites=["Prepare Dataset"]
    )

    print("\n📋 Procedures learned:")
    for name in memory.procedures.keys():
        print(f"  ✓ {name}")

    # Get procedure
    print("\n" + "=" * 60)
    print("RETRIEVING PROCEDURE")
    print("=" * 60)

    deploy_proc = memory.get_procedure("Deploy Web Application")
    print("\n'Deploy Web Application' steps:")
    for i, step in enumerate(deploy_proc["steps"], 1):
        print(f"  {i}. {step}")

    # Execute procedure
    print("\n" + "=" * 60)
    print("EXECUTING PROCEDURE")
    print("=" * 60)

    result = memory.execute_procedure("Debug Python Error")
    if result["success"]:
        print("\n✓ Procedure executed successfully:")
        for i, step in enumerate(result["steps"], 1):
            print(f"  {i}. {step}")

    # Get by category
    print("\n" + "=" * 60)
    print("PROCEDURES BY CATEGORY")
    print("=" * 60)

    devops_procs = memory.get_procedures_by_category("devops")
    print("\nDevOps Procedures:")
    for name in devops_procs.keys():
        print(f"  - {name}")


def demo_cognitive_integration():
    """Demo using all three memory types together."""
    print("\n" + "=" * 60)
    print("INTEGRATED COGNITIVE MEMORY SYSTEM")
    print("=" * 60)

    episodic = EpisodicMemory()
    semantic = SemanticMemory()
    procedural = ProceduralMemory()

    # Scenario: Learning to code
    print("\n📖 Scenario: Learning Python Programming")

    # Episodic: Record experiences
    print("\n1. Recording experiences (Episodic):")
    episodic.save_context(
        {"input": "Started learning Python today"},
        {"output": "Great choice! Python is beginner-friendly"}
    )
    episodic.save_context(
        {"input": "Wrote my first function"},
        {"output": "Congratulations on this milestone!"}
    )
    print("  ✓ Experiences recorded")

    # Semantic: Store facts learned
    print("\n2. Storing knowledge (Semantic):")
    semantic.add_fact("Functions are reusable blocks of code", "python")
    semantic.add_fact("Variables store data values", "python")
    print("  ✓ Facts stored")

    # Procedural: Learn how to do things
    print("\n3. Learning procedures (Procedural):")
    procedural.add_procedure(
        name="Write Python Function",
        steps=[
            "Use 'def' keyword followed by function name",
            "Add parameters in parentheses",
            "Indent the function body",
            "Use 'return' to output result",
        ],
        category="python"
    )
    print("  ✓ Procedure learned")

    # Query the integrated system
    print("\n" + "=" * 60)
    print("QUERYING INTEGRATED SYSTEM")
    print("=" * 60)

    print("\nQ: What have I learned?")
    print("\nEpisodic (When):")
    recent = episodic.get_recent_episodes(2)
    for ep in recent:
        print(f"  - {ep['input']}")

    print("\nSemantic (What):")
    facts = semantic.get_facts_by_category("python")
    for fact in facts:
        print(f"  - {fact}")

    print("\nProcedural (How):")
    proc = procedural.get_procedure("Write Python Function")
    for i, step in enumerate(proc["steps"], 1):
        print(f"  {i}. {step}")


if __name__ == "__main__":
    print("\n" + "🧠 Cognitive-Inspired Memory Types Demo 🧠".center(60))
    print("=" * 60)

    demo_episodic_memory()
    demo_semantic_memory()
    demo_procedural_memory()
    demo_cognitive_integration()

    print("\n✅ All cognitive memory demos completed successfully!")
    print("\nThese memory types are inspired by human cognitive architecture:")
    print("  🗓️  Episodic: 'I remember when...' (autobiographical)")
    print("  📚 Semantic: 'I know that...' (facts and concepts)")
    print("  🔧 Procedural: 'I know how to...' (skills and procedures)")
