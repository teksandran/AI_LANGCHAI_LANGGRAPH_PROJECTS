"""
Custom Memory Types:
15. WindowMemory - Advanced windowing with overlap
16. CheckpointMemory - Save and restore memory states
17. LongTermMemory - Persistent long-term storage with semantic search
"""

from typing import Dict, List, Any, Optional
from langchain.memory.chat_memory import BaseChatMemory, BaseChatMessageHistory
from langchain.schema import BaseMessage, HumanMessage, AIMessage
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langchain.vectorstores import FAISS
from langchain.chains import LLMChain
from langchain.prompts import PromptTemplate
import json
import pickle
from datetime import datetime
from pathlib import Path
import os
from dotenv import load_dotenv

load_dotenv()


# ============================================================================
# 15. WindowMemory - Advanced windowing with overlap
# ============================================================================

class WindowMemory(BaseChatMemory):
    """
    Advanced windowing memory with overlapping context.
    Maintains a sliding window with configurable overlap for context continuity.
    """

    window_size: int = 5
    overlap: int = 1
    messages: List[BaseMessage] = []
    memory_key: str = "window_history"

    @property
    def memory_variables(self) -> List[str]:
        return [self.memory_key]

    def load_memory_variables(self, inputs: Dict[str, Any]) -> Dict[str, str]:
        """Load windowed messages with overlap."""
        if len(self.messages) <= self.window_size:
            # Return all messages if within window
            formatted = self._format_messages(self.messages)
        else:
            # Get last window_size messages
            window_messages = self.messages[-self.window_size:]
            formatted = self._format_messages(window_messages)

        return {self.memory_key: formatted}

    def _format_messages(self, messages: List[BaseMessage]) -> str:
        """Format messages as string."""
        formatted = []
        for msg in messages:
            role = "Human" if isinstance(msg, HumanMessage) else "AI"
            formatted.append(f"{role}: {msg.content}")
        return "\n".join(formatted)

    def save_context(self, inputs: Dict[str, Any], outputs: Dict[str, Any]) -> None:
        """Save context with windowing."""
        input_str = inputs.get("input", "")
        output_str = outputs.get("output", "")

        self.messages.append(HumanMessage(content=input_str))
        self.messages.append(AIMessage(content=output_str))

        # Apply windowing with overlap
        if len(self.messages) > (self.window_size + self.overlap):
            # Keep overlap messages when sliding window
            self.messages = self.messages[-(self.window_size + self.overlap):]

    def clear(self) -> None:
        """Clear memory."""
        self.messages = []


# ============================================================================
# 16. CheckpointMemory - Save and restore memory states
# ============================================================================

class CheckpointMemory(BaseChatMemory):
    """
    Memory with checkpoint/restore capabilities.
    Save memory states at any point and restore later.
    """

    messages: List[BaseMessage] = []
    checkpoints: Dict[str, List[BaseMessage]] = {}
    memory_key: str = "checkpoint_history"
    checkpoint_dir: str = "./memory_checkpoints"

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        # Create checkpoint directory
        Path(self.checkpoint_dir).mkdir(exist_ok=True)

    @property
    def memory_variables(self) -> List[str]:
        return [self.memory_key]

    def load_memory_variables(self, inputs: Dict[str, Any]) -> Dict[str, str]:
        """Load current memory state."""
        formatted = self._format_messages(self.messages)
        return {self.memory_key: formatted}

    def _format_messages(self, messages: List[BaseMessage]) -> str:
        """Format messages as string."""
        formatted = []
        for msg in messages:
            role = "Human" if isinstance(msg, HumanMessage) else "AI"
            formatted.append(f"{role}: {msg.content}")
        return "\n".join(formatted)

    def save_context(self, inputs: Dict[str, Any], outputs: Dict[str, Any]) -> None:
        """Save conversation context."""
        input_str = inputs.get("input", "")
        output_str = outputs.get("output", "")

        self.messages.append(HumanMessage(content=input_str))
        self.messages.append(AIMessage(content=output_str))

    def create_checkpoint(self, checkpoint_name: str) -> None:
        """Create a checkpoint of current memory state."""
        import copy
        self.checkpoints[checkpoint_name] = copy.deepcopy(self.messages)
        print(f"✓ Checkpoint created: {checkpoint_name} ({len(self.messages)} messages)")

    def restore_checkpoint(self, checkpoint_name: str) -> bool:
        """Restore memory from a checkpoint."""
        if checkpoint_name in self.checkpoints:
            import copy
            self.messages = copy.deepcopy(self.checkpoints[checkpoint_name])
            print(f"✓ Restored checkpoint: {checkpoint_name} ({len(self.messages)} messages)")
            return True
        return False

    def save_checkpoint_to_disk(self, checkpoint_name: str) -> None:
        """Save checkpoint to disk."""
        if checkpoint_name in self.checkpoints:
            filepath = Path(self.checkpoint_dir) / f"{checkpoint_name}.pkl"
            with open(filepath, 'wb') as f:
                pickle.dump(self.checkpoints[checkpoint_name], f)
            print(f"✓ Saved checkpoint to disk: {filepath}")

    def load_checkpoint_from_disk(self, checkpoint_name: str) -> bool:
        """Load checkpoint from disk."""
        filepath = Path(self.checkpoint_dir) / f"{checkpoint_name}.pkl"
        if filepath.exists():
            with open(filepath, 'rb') as f:
                self.messages = pickle.load(f)
            print(f"✓ Loaded checkpoint from disk: {filepath}")
            return True
        return False

    def list_checkpoints(self) -> List[str]:
        """List all available checkpoints."""
        return list(self.checkpoints.keys())

    def clear(self) -> None:
        """Clear current memory (checkpoints preserved)."""
        self.messages = []


# ============================================================================
# 17. LongTermMemory - Persistent long-term storage with semantic search
# ============================================================================

class LongTermMemory(BaseChatMemory):
    """
    Long-term memory with semantic search capabilities.
    Stores historical conversations and retrieves relevant context.
    """

    vectorstore: Optional[Any] = None
    embeddings: Optional[Any] = None
    memory_key: str = "long_term_context"
    max_relevant_memories: int = 3
    storage_file: str = "./long_term_memory.json"
    all_memories: List[Dict[str, Any]] = []

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        if self.embeddings is None:
            self.embeddings = OpenAIEmbeddings()
        self._load_from_disk()
        self._rebuild_vectorstore()

    @property
    def memory_variables(self) -> List[str]:
        return [self.memory_key]

    def load_memory_variables(self, inputs: Dict[str, Any]) -> Dict[str, str]:
        """Load relevant long-term memories based on current input."""
        current_input = inputs.get("input", "")

        if not current_input or not self.vectorstore:
            return {self.memory_key: ""}

        # Search for relevant memories
        try:
            relevant_docs = self.vectorstore.similarity_search(
                current_input,
                k=self.max_relevant_memories
            )

            if relevant_docs:
                context = "Relevant past conversations:\n"
                for i, doc in enumerate(relevant_docs, 1):
                    context += f"{i}. {doc.page_content}\n"
                return {self.memory_key: context}
        except:
            pass

        return {self.memory_key: ""}

    def save_context(self, inputs: Dict[str, Any], outputs: Dict[str, Any]) -> None:
        """Save conversation to long-term memory."""
        input_str = inputs.get("input", "")
        output_str = outputs.get("output", "")

        # Create memory entry
        memory_entry = {
            "timestamp": datetime.now().isoformat(),
            "input": input_str,
            "output": output_str,
            "combined": f"User: {input_str}\nAI: {output_str}"
        }

        self.all_memories.append(memory_entry)

        # Add to vector store
        if self.vectorstore is None:
            self._initialize_vectorstore(memory_entry["combined"])
        else:
            self.vectorstore.add_texts([memory_entry["combined"]])

        # Persist to disk
        self._save_to_disk()

    def _initialize_vectorstore(self, first_text: str) -> None:
        """Initialize vector store with first entry."""
        self.vectorstore = FAISS.from_texts(
            [first_text],
            embedding=self.embeddings
        )

    def _rebuild_vectorstore(self) -> None:
        """Rebuild vector store from all memories."""
        if self.all_memories:
            texts = [mem["combined"] for mem in self.all_memories]
            self.vectorstore = FAISS.from_texts(texts, embedding=self.embeddings)

    def _save_to_disk(self) -> None:
        """Save memories to disk."""
        with open(self.storage_file, 'w') as f:
            json.dump(self.all_memories, f, indent=2)

    def _load_from_disk(self) -> None:
        """Load memories from disk."""
        if Path(self.storage_file).exists():
            with open(self.storage_file, 'r') as f:
                self.all_memories = json.load(f)

    def search_memories(self, query: str, k: int = 5) -> List[Dict]:
        """Search long-term memories."""
        if not self.vectorstore:
            return []

        docs = self.vectorstore.similarity_search(query, k=k)
        return [{"content": doc.page_content} for doc in docs]

    def clear(self) -> None:
        """Clear all long-term memories."""
        self.all_memories = []
        self.vectorstore = None
        if Path(self.storage_file).exists():
            Path(self.storage_file).unlink()


# ============================================================================
# Demo Functions
# ============================================================================

def demo_window_memory():
    """Demo WindowMemory."""
    print("\n" + "=" * 60)
    print("WINDOW MEMORY WITH OVERLAP")
    print("=" * 60)

    memory = WindowMemory(window_size=4, overlap=1)

    # Add multiple messages
    conversations = [
        ("Message 1", "Response 1"),
        ("Message 2", "Response 2"),
        ("Message 3", "Response 3"),
        ("Message 4", "Response 4"),
        ("Message 5", "Response 5"),
        ("Message 6", "Response 6"),
    ]

    for i, (user_msg, ai_msg) in enumerate(conversations, 1):
        memory.save_context({"input": user_msg}, {"output": ai_msg})
        print(f"\nAfter message {i}:")
        print(f"Total messages in memory: {len(memory.messages)}")
        print(f"Window: {memory.load_memory_variables({})['window_history']}")


def demo_checkpoint_memory():
    """Demo CheckpointMemory."""
    print("\n" + "=" * 60)
    print("CHECKPOINT MEMORY")
    print("=" * 60)

    memory = CheckpointMemory()

    # Build conversation
    memory.save_context({"input": "Hello"}, {"output": "Hi there!"})
    memory.save_context({"input": "How are you?"}, {"output": "I'm doing well!"})

    # Create checkpoint
    memory.create_checkpoint("checkpoint_1")

    # Continue conversation
    memory.save_context({"input": "Tell me about Python"}, {"output": "Python is great!"})
    memory.save_context({"input": "And JavaScript?"}, {"output": "JS is versatile!"})

    print(f"\nCurrent state: {len(memory.messages)} messages")

    # Create another checkpoint
    memory.create_checkpoint("checkpoint_2")

    # Add more messages
    memory.save_context({"input": "More stuff"}, {"output": "More responses"})

    print(f"After more messages: {len(memory.messages)} messages")

    # Restore checkpoint
    memory.restore_checkpoint("checkpoint_1")
    print(f"After restore: {len(memory.messages)} messages")

    # Save to disk
    memory.save_checkpoint_to_disk("checkpoint_1")

    print(f"\nAvailable checkpoints: {memory.list_checkpoints()}")


def demo_long_term_memory():
    """Demo LongTermMemory."""
    print("\n" + "=" * 60)
    print("LONG-TERM MEMORY WITH SEMANTIC SEARCH")
    print("=" * 60)

    memory = LongTermMemory(storage_file="./demo_long_term_memory.json")

    # Add historical conversations
    past_convos = [
        ("I love Python programming", "Python is excellent for many tasks!"),
        ("Tell me about machine learning", "ML is a subset of AI focused on learning from data."),
        ("How do I optimize database queries?", "Use indexes and analyze query plans."),
        ("What's the best web framework?", "It depends on your needs - Django, Flask, FastAPI are all great."),
    ]

    print("\nBuilding long-term memory...")
    for user, ai in past_convos:
        memory.save_context({"input": user}, {"output": ai})
        print(f"✓ Stored: {user[:50]}...")

    # Search for relevant memories
    print("\n" + "=" * 60)
    print("SEMANTIC SEARCH")
    print("=" * 60)

    queries = [
        "programming languages",
        "artificial intelligence",
        "database performance",
    ]

    for query in queries:
        print(f"\n🔍 Query: {query}")
        results = memory.search_memories(query, k=2)
        for i, result in enumerate(results, 1):
            print(f"  {i}. {result['content'][:80]}...")


if __name__ == "__main__":
    print("\n" + "💾 Advanced Memory Types Demo 💾".center(60))
    print("=" * 60)

    demo_window_memory()
    demo_checkpoint_memory()
    demo_long_term_memory()

    print("\n✅ All demos completed successfully!")
