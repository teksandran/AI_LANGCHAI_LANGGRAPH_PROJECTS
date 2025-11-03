"""
Conceptual Memory Types in LangChain (Python)

This file demonstrates conceptual/advanced memory patterns:
1. EphemeralMemory - Temporary, session-only memory
2. SemanticMemory - Knowledge and facts memory
3. EpisodicMemory - Event and experience memory
4. ProceduralMemory - Skills and how-to memory

These represent different cognitive memory systems inspired by human memory
"""

import os
import time
from datetime import datetime, timedelta
from typing import Dict, List, Any
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langchain.chains import ConversationChain
from langchain.memory import ConversationBufferMemory
from langchain.vectorstores import FAISS
from langchain.schema import HumanMessage, AIMessage

# Load environment variables
load_dotenv()

llm = ChatOpenAI(
    temperature=0.7,
    model_name="gpt-3.5-turbo",
    openai_api_key=os.getenv("OPENAI_API_KEY")
)

embeddings = OpenAIEmbeddings(openai_api_key=os.getenv("OPENAI_API_KEY"))


class EphemeralMemory(ConversationBufferMemory):
    """
    1. EphemeralMemory
    Temporary memory that exists only during the session
    Automatically cleared when session ends or timeout occurs
    Best for: Privacy-sensitive applications, temporary contexts
    """

    def __init__(self, timeout_seconds=300, auto_expire=True, **kwargs):
        super().__init__(**kwargs)
        self.timeout = timeout_seconds
        self.created_at = time.time()
        self.auto_expire = auto_expire

    def load_memory_variables(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        # Check if memory has expired
        if self.auto_expire and time.time() - self.created_at > self.timeout:
            print("⏰ Memory expired, clearing...")
            self.clear()
            self.created_at = time.time()

        return super().load_memory_variables(inputs)

    def get_remaining_time(self) -> int:
        """Get remaining time in seconds"""
        elapsed = time.time() - self.created_at
        remaining = max(0, self.timeout - elapsed)
        return int(remaining)


def demonstrate_ephemeral_memory():
    """Demonstrate EphemeralMemory"""
    print("\n" + "=" * 50)
    print("1. EphemeralMemory")
    print("=" * 50)
    print("Description: Temporary, session-only memory (auto-expires)\n")

    # Create ephemeral memory with 30-second timeout
    memory = EphemeralMemory(
        timeout_seconds=30,
        return_messages=True,
        memory_key="history"
    )

    chain = ConversationChain(llm=llm, memory=memory, verbose=False)

    print("Creating temporary session (expires in 30 seconds)...\n")

    # First conversation
    response1 = chain.predict(input="Remember this secret code: ALPHA-7-BRAVO")
    print("User: Remember this secret code: ALPHA-7-BRAVO")
    print(f"AI: {response1}")
    print(f"⏱️  Time remaining: {memory.get_remaining_time()}s")

    # Immediate recall
    response2 = chain.predict(input="What was the secret code?")
    print("\nUser: What was the secret code?")
    print(f"AI: {response2}")
    print(f"⏱️  Time remaining: {memory.get_remaining_time()}s")

    # Simulate timeout
    print("\n⏳ Simulating 31 seconds passing...")
    memory.created_at = time.time() - 31  # Simulate 31 seconds ago

    response3 = chain.predict(input="What was the secret code again?")
    print("\nUser: What was the secret code again?")
    print(f"AI: {response3}")
    print("✅ Memory auto-expired and cleared for privacy")

    print("\n📊 Use Cases:")
    print("- Privacy-sensitive conversations")
    print("- Temporary support sessions")
    print("- One-time authentication contexts")
    print("- GDPR-compliant temporary data")


class SemanticMemory:
    """
    2. SemanticMemory
    Stores factual knowledge and concepts
    Organized by meaning and relationships
    Best for: Knowledge bases, fact retention, Q&A systems
    """

    def __init__(self, embeddings):
        self.embeddings = embeddings
        self.facts = {}
        # Initialize with a dummy document
        self.vectorstore = FAISS.from_texts(
            ["Initial knowledge base"],
            embeddings
        )

    def learn(self, topic: str, fact: str, metadata: Dict = None):
        """Learn a new fact"""
        metadata = metadata or {}

        # Store in vector store for semantic search
        self.vectorstore.add_texts(
            [f"{topic}: {fact}"],
            metadatas=[{"topic": topic, "timestamp": datetime.now().isoformat(), **metadata}]
        )

        # Also store in structured format
        if topic not in self.facts:
            self.facts[topic] = []
        self.facts[topic].append(fact)

        print(f"✅ Learned: [{topic}] {fact}")

    def recall(self, query: str, k: int = 3):
        """Recall facts using semantic search"""
        results = self.vectorstore.similarity_search(query, k=k)
        return results

    def get_topic_facts(self, topic: str):
        """Get all facts about a topic"""
        return self.facts.get(topic, [])

    def get_all_topics(self):
        """Get all learned topics"""
        return list(self.facts.keys())


def demonstrate_semantic_memory():
    """Demonstrate SemanticMemory"""
    print("\n\n" + "=" * 50)
    print("2. SemanticMemory")
    print("=" * 50)
    print("Description: Stores facts and knowledge (like a knowledge base)\n")

    semantic_memory = SemanticMemory(embeddings)

    # Learn various facts
    print("Learning facts...\n")

    semantic_memory.learn(
        "JavaScript",
        "JavaScript is a high-level, interpreted programming language.",
        {"category": "programming"}
    )

    semantic_memory.learn(
        "JavaScript",
        "JavaScript supports event-driven, functional, and imperative programming.",
        {"category": "programming"}
    )

    semantic_memory.learn(
        "Python",
        "Python emphasizes code readability with significant whitespace.",
        {"category": "programming"}
    )

    semantic_memory.learn(
        "Machine Learning",
        "Machine learning is a subset of AI focused on learning from data.",
        {"category": "ai"}
    )

    semantic_memory.learn(
        "Neural Networks",
        "Neural networks are computing systems inspired by biological neural networks.",
        {"category": "ai"}
    )

    # Recall facts semantically
    print("\n--- Semantic Recall ---\n")

    print("Query: 'Tell me about programming languages'")
    programming_facts = semantic_memory.recall("programming languages", k=2)
    for i, doc in enumerate(programming_facts, 1):
        print(f"{i}. {doc.page_content}")

    print("\nQuery: 'What is AI and learning?'")
    ai_facts = semantic_memory.recall("AI and learning", k=2)
    for i, doc in enumerate(ai_facts, 1):
        print(f"{i}. {doc.page_content}")

    print("\n--- Structured Knowledge ---")
    print(f"Topics learned: {semantic_memory.get_all_topics()}")
    print(f"JavaScript facts: {semantic_memory.get_topic_facts('JavaScript')}")

    print("\n📊 Use Cases:")
    print("- FAQ and knowledge bases")
    print("- Educational tutoring systems")
    print("- Document Q&A systems")
    print("- Expert systems")


class EpisodicMemory:
    """
    3. EpisodicMemory
    Stores specific events and experiences with temporal context
    Remembers when and where things happened
    Best for: Conversation history, user journey tracking, audit logs
    """

    def __init__(self):
        self.episodes = []
        self.session_start = datetime.now()

    def record_episode(self, event: str, context: Dict = None):
        """Record a new episode"""
        context = context or {}

        episode = {
            "id": len(self.episodes) + 1,
            "event": event,
            "timestamp": datetime.now(),
            "relative_time": (datetime.now() - self.session_start).total_seconds(),
            "context": {
                "location": context.get("location", "unknown"),
                "mood": context.get("mood", "neutral"),
                "participants": context.get("participants", []),
                **context
            }
        }

        self.episodes.append(episode)
        print(f"📝 Recorded episode #{episode['id']}: {event}")
        return episode

    def recall_recent(self, count: int = 5):
        """Recall most recent episodes"""
        return self.episodes[-count:]

    def recall_by_time_range(self, start_time: datetime, end_time: datetime):
        """Recall episodes within a time range"""
        return [
            ep for ep in self.episodes
            if start_time <= ep["timestamp"] <= end_time
        ]

    def recall_by_context(self, context_key: str, context_value: Any):
        """Recall episodes by context"""
        return [
            ep for ep in self.episodes
            if ep["context"].get(context_key) == context_value
        ]

    def summarize(self):
        """Summarize the episodic memory"""
        duration = (datetime.now() - self.session_start).total_seconds()
        minutes = int(duration / 60)

        return {
            "total_episodes": len(self.episodes),
            "session_duration": f"{minutes} minutes",
            "first_episode": self.episodes[0] if self.episodes else None,
            "last_episode": self.episodes[-1] if self.episodes else None,
            "locations": list(set(ep["context"]["location"] for ep in self.episodes)),
            "moods": list(set(ep["context"]["mood"] for ep in self.episodes))
        }


def demonstrate_episodic_memory():
    """Demonstrate EpisodicMemory"""
    print("\n\n" + "=" * 50)
    print("3. EpisodicMemory")
    print("=" * 50)
    print("Description: Stores events and experiences with context\n")

    episodic_memory = EpisodicMemory()

    # Record a series of events
    print("Recording events throughout a user session...\n")

    episodic_memory.record_episode("User logged in", {
        "location": "homepage",
        "mood": "neutral"
    })

    episodic_memory.record_episode("User asked about product pricing", {
        "location": "pricing-page",
        "mood": "curious",
        "participants": ["user", "chatbot"]
    })

    episodic_memory.record_episode("User viewed premium plan details", {
        "location": "pricing-page",
        "mood": "interested"
    })

    episodic_memory.record_episode("User requested a demo", {
        "location": "demo-request-form",
        "mood": "engaged",
        "participants": ["user", "chatbot", "sales-bot"]
    })

    episodic_memory.record_episode("User scheduled meeting", {
        "location": "calendar",
        "mood": "satisfied"
    })

    # Recall episodes
    print("\n--- Recent Episodes ---")
    recent = episodic_memory.recall_recent(3)
    for ep in recent:
        print(f"{ep['id']}. [{ep['context']['location']}] {ep['event']} (mood: {ep['context']['mood']})")

    print("\n--- Episodes at Pricing Page ---")
    pricing_events = episodic_memory.recall_by_context("location", "pricing-page")
    for ep in pricing_events:
        print(f"{ep['id']}. {ep['event']} (mood: {ep['context']['mood']})")

    print("\n--- Session Summary ---")
    summary = episodic_memory.summarize()
    print(f"Total episodes: {summary['total_episodes']}")
    print(f"Duration: {summary['session_duration']}")
    print(f"Locations visited: {summary['locations']}")
    print(f"Moods: {summary['moods']}")

    print("\n📊 Use Cases:")
    print("- User journey tracking")
    print("- Conversation context awareness")
    print("- Personalized recommendations")
    print("- Debugging and audit logs")
    print("- Customer behavior analysis")


class ProceduralMemory:
    """
    4. ProceduralMemory
    Stores skills, procedures, and how-to knowledge
    Remembers how to perform tasks
    Best for: Task automation, workflow assistance, skill training
    """

    def __init__(self):
        self.procedures = {}
        self.execution_history = []

    def learn_procedure(self, name: str, steps: List[Dict], metadata: Dict = None):
        """Learn a new procedure"""
        metadata = metadata or {}

        self.procedures[name] = {
            "name": name,
            "steps": steps,
            "metadata": {
                "learned_at": datetime.now(),
                "times_executed": 0,
                "success_rate": 0,
                **metadata
            }
        }

        print(f"✅ Learned procedure: {name} ({len(steps)} steps)")

    def execute_procedure(self, name: str, context: Dict = None):
        """Execute a learned procedure"""
        context = context or {}

        if name not in self.procedures:
            raise ValueError(f"Procedure '{name}' not found")

        procedure = self.procedures[name]

        print(f"\n🔄 Executing: {name}")
        execution = {
            "procedure": name,
            "start_time": datetime.now(),
            "steps": [],
            "context": context
        }

        for i, step in enumerate(procedure["steps"], 1):
            print(f"  {i}. {step['action']}")

            # Simulate step execution
            step_result = {
                "step": i,
                "action": step["action"],
                "status": "completed",
                "timestamp": datetime.now()
            }

            execution["steps"].append(step_result)
            time.sleep(0.1)  # Small delay for realism

        execution["end_time"] = datetime.now()
        execution["duration"] = (execution["end_time"] - execution["start_time"]).total_seconds()
        execution["status"] = "success"

        self.execution_history.append(execution)

        # Update procedure metadata
        procedure["metadata"]["times_executed"] += 1
        procedure["metadata"]["last_executed"] = datetime.now()

        print(f"✅ Completed in {execution['duration']:.2f}s")
        return execution

    def get_procedure(self, name: str):
        """Get a specific procedure"""
        return self.procedures.get(name)

    def get_all_procedures(self):
        """Get all learned procedures"""
        return [
            {
                "name": name,
                "step_count": len(proc["steps"]),
                "times_executed": proc["metadata"]["times_executed"],
                "last_executed": proc["metadata"].get("last_executed")
            }
            for name, proc in self.procedures.items()
        ]

    def get_execution_history(self, procedure_name: str = None):
        """Get execution history"""
        if procedure_name:
            return [ex for ex in self.execution_history if ex["procedure"] == procedure_name]
        return self.execution_history


def demonstrate_procedural_memory():
    """Demonstrate ProceduralMemory"""
    print("\n\n" + "=" * 50)
    print("4. ProceduralMemory")
    print("=" * 50)
    print("Description: Stores procedures and how-to knowledge\n")

    procedural_memory = ProceduralMemory()

    # Learn procedures
    print("Learning procedures...\n")

    procedural_memory.learn_procedure("deploy_application", [
        {"action": "Run tests", "command": "pytest"},
        {"action": "Build application", "command": "python setup.py build"},
        {"action": "Create Docker image", "command": "docker build -t app:latest ."},
        {"action": "Push to registry", "command": "docker push app:latest"},
        {"action": "Deploy to production", "command": "kubectl apply -f deployment.yml"},
        {"action": "Verify deployment", "command": "kubectl rollout status deployment/app"}
    ], {
        "category": "devops",
        "difficulty": "intermediate"
    })

    procedural_memory.learn_procedure("troubleshoot_server", [
        {"action": "Check server status", "command": "systemctl status app"},
        {"action": "Check logs", "command": "tail -f /var/log/app.log"},
        {"action": "Check disk space", "command": "df -h"},
        {"action": "Check memory usage", "command": "free -h"},
        {"action": "Restart service if needed", "command": "systemctl restart app"}
    ], {
        "category": "troubleshooting",
        "difficulty": "beginner"
    })

    # Execute procedures
    procedural_memory.execute_procedure("deploy_application", {
        "environment": "production",
        "version": "v2.1.0"
    })

    procedural_memory.execute_procedure("troubleshoot_server", {
        "server": "prod-server-01",
        "issue": "high-cpu"
    })

    # Show learned procedures
    print("\n--- Learned Procedures ---")
    all_procedures = procedural_memory.get_all_procedures()
    for proc in all_procedures:
        print(f"- {proc['name']}: {proc['step_count']} steps, executed {proc['times_executed']} times")

    # Show execution history
    print("\n--- Recent Executions ---")
    history = procedural_memory.get_execution_history()
    for i, exec in enumerate(history, 1):
        print(f"{i}. {exec['procedure']} - {exec['status']} ({exec['duration']:.2f}s)")

    print("\n📊 Use Cases:")
    print("- Automated task execution")
    print("- DevOps runbooks")
    print("- Customer support workflows")
    print("- Onboarding and training")
    print("- Quality assurance procedures")


def demonstrate_integrated_memory():
    """Demonstrate how all memory types work together"""
    print("\n\n" + "=" * 50)
    print("Integrated Memory System")
    print("=" * 50)
    print("Description: Using all memory types together\n")

    print("🧠 Cognitive Architecture:")
    print("┌─────────────────────────────────────────────┐")
    print("│         INTEGRATED MEMORY SYSTEM            │")
    print("├─────────────────────────────────────────────┤")
    print("│                                             │")
    print("│  Ephemeral Memory    → Working memory       │")
    print("│  Semantic Memory     → Knowledge base       │")
    print("│  Episodic Memory     → Experience log       │")
    print("│  Procedural Memory   → Skill library        │")
    print("│                                             │")
    print("└─────────────────────────────────────────────┘")

    print("\nExample: Customer Support Bot")
    print("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")

    print("\n1. Ephemeral: Stores current conversation context (expires after session)")
    print("   'Customer mentioned issue with order #12345'")

    print("\n2. Semantic: Knows product facts and policies")
    print("   'Our return policy is 30 days with original receipt'")

    print("\n3. Episodic: Remembers customer history")
    print("   'Customer previously contacted about shipping on June 15th'")

    print("\n4. Procedural: Knows how to process returns")
    print("   'Step 1: Verify order, Step 2: Create return label, Step 3: Process refund'")

    print("\n✅ Result: Comprehensive, context-aware assistance")
    print("   The bot can provide informed help using multiple memory systems")


def main():
    """Main execution function"""
    print("🧠 LangChain Conceptual Memory Types (Python)")
    print("=" * 60)
    print("Inspired by human cognitive memory systems\n")

    try:
        demonstrate_ephemeral_memory()
        demonstrate_semantic_memory()
        demonstrate_episodic_memory()
        demonstrate_procedural_memory()
        demonstrate_integrated_memory()

        print("\n\n✅ All conceptual memory demonstrations completed!")
        print("\n💡 These memory types can be combined to create sophisticated AI systems")
        print("   that remember like humans: facts, experiences, skills, and context.")

    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
