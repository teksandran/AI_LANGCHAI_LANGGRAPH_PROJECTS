"""
Tool Orchestration Graph and Memory-Augmented Graph Implementation
Demonstrates advanced tool management and memory integration
"""

from typing import TypedDict, Annotated, Literal
from langgraph.graph import StateGraph, END
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage, SystemMessage
from langchain_openai import ChatOpenAI
from langchain_core.tools import tool
import operator
import json


# Tool definitions
@tool
def calculator(expression: str) -> str:
    """Perform mathematical calculations"""
    try:
        result = eval(expression, {"__builtins__": {}}, {})
        return f"Calculation result: {result}"
    except Exception as e:
        return f"Calculation error: {str(e)}"


@tool
def web_search(query: str) -> str:
    """Search the web for information"""
    # Mock search results
    results = {
        "langgraph": "LangGraph is a framework for building stateful applications with LLMs...",
        "python": "Python is a high-level programming language...",
        "ai": "Artificial Intelligence is the simulation of human intelligence..."
    }

    for key, value in results.items():
        if key in query.lower():
            return f"Search result: {value}"

    return f"Search result: General information about {query}"


@tool
def code_analyzer(code: str) -> str:
    """Analyze code and provide insights"""
    return f"Code analysis: {len(code)} characters, appears to be well-structured."


@tool
def data_fetcher(source: str) -> str:
    """Fetch data from various sources"""
    return f"Data fetched from {source}: [Sample data returned]"


@tool
def file_writer(filename: str, content: str) -> str:
    """Write content to a file (simulated)"""
    return f"File '{filename}' written successfully with {len(content)} characters."


# Tool Orchestration Graph
class ToolOrchestrationState(TypedDict):
    """State for tool orchestration"""
    messages: Annotated[list[BaseMessage], operator.add]
    task: str
    tool_plan: list[dict]
    tool_results: dict
    current_tool_index: int
    orchestration_complete: bool


def tool_planner(state: ToolOrchestrationState) -> ToolOrchestrationState:
    """Plan which tools to use and in what order"""
    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)

    task = state.get("task", "")

    system_prompt = """You are a tool orchestration planner. Available tools:
- calculator(expression): Math calculations
- web_search(query): Search for information
- code_analyzer(code): Analyze code
- data_fetcher(source): Fetch data
- file_writer(filename, content): Write files

Create a plan specifying which tools to use and in what order.
Format as JSON array: [{"tool": "tool_name", "args": {"arg1": "value1"}, "reason": "why"}]
"""

    messages = [
        SystemMessage(content=system_prompt),
        HumanMessage(content=f"Task: {task}\n\nCreate tool execution plan:")
    ]

    response = llm.invoke(messages)

    # Parse tool plan (simplified parsing)
    try:
        # Extract JSON from response
        content = response.content
        if "```json" in content:
            json_str = content.split("```json")[1].split("```")[0].strip()
        elif "```" in content:
            json_str = content.split("```")[1].split("```")[0].strip()
        else:
            json_str = content

        tool_plan = json.loads(json_str)
    except:
        # Fallback plan
        tool_plan = [
            {"tool": "web_search", "args": {"query": task}, "reason": "Gather information"}
        ]

    return {
        "messages": [AIMessage(content=f"Tool plan created with {len(tool_plan)} steps")],
        "task": task,
        "tool_plan": tool_plan,
        "tool_results": {},
        "current_tool_index": 0,
        "orchestration_complete": False
    }


def tool_executor(state: ToolOrchestrationState) -> ToolOrchestrationState:
    """Execute the current tool in the plan"""
    tool_plan = state.get("tool_plan", [])
    current_index = state.get("current_tool_index", 0)
    tool_results = state.get("tool_results", {})

    if current_index >= len(tool_plan):
        return {
            "messages": [AIMessage(content="All tools executed")],
            "task": state["task"],
            "tool_plan": tool_plan,
            "tool_results": tool_results,
            "current_tool_index": current_index,
            "orchestration_complete": True
        }

    current_tool_spec = tool_plan[current_index]
    tool_name = current_tool_spec.get("tool", "")
    tool_args = current_tool_spec.get("args", {})

    # Execute tool
    result = "Tool execution simulated"

    if tool_name == "calculator":
        result = calculator.invoke(tool_args)
    elif tool_name == "web_search":
        result = web_search.invoke(tool_args)
    elif tool_name == "code_analyzer":
        result = code_analyzer.invoke(tool_args)
    elif tool_name == "data_fetcher":
        result = data_fetcher.invoke(tool_args)
    elif tool_name == "file_writer":
        result = file_writer.invoke(tool_args)

    tool_results[f"step_{current_index}_{tool_name}"] = result

    return {
        "messages": [AIMessage(content=f"Executed {tool_name}: {result[:100]}...")],
        "task": state["task"],
        "tool_plan": tool_plan,
        "tool_results": tool_results,
        "current_tool_index": current_index + 1,
        "orchestration_complete": False
    }


def tool_synthesizer(state: ToolOrchestrationState) -> ToolOrchestrationState:
    """Synthesize results from all tools"""
    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.3)

    tool_results = state.get("tool_results", {})
    task = state.get("task", "")

    results_text = "\n".join([f"{k}: {v}" for k, v in tool_results.items()])

    messages = [
        SystemMessage(content="Synthesize the tool results into a coherent response."),
        HumanMessage(content=f"Original task: {task}\n\nTool results:\n{results_text}\n\nProvide synthesis:")
    ]

    response = llm.invoke(messages)

    return {
        "messages": [AIMessage(content=f"Synthesis complete: {response.content}")],
        "task": task,
        "tool_plan": state["tool_plan"],
        "tool_results": tool_results,
        "current_tool_index": state["current_tool_index"],
        "orchestration_complete": True
    }


def should_continue_execution(state: ToolOrchestrationState) -> Literal["executor", "synthesizer"]:
    """Check if more tools need execution"""
    current_index = state.get("current_tool_index", 0)
    tool_plan = state.get("tool_plan", [])

    if current_index < len(tool_plan):
        return "executor"
    return "synthesizer"


def create_tool_orchestration_graph():
    """Create a tool orchestration graph"""

    workflow = StateGraph(ToolOrchestrationState)

    workflow.add_node("planner", tool_planner)
    workflow.add_node("executor", tool_executor)
    workflow.add_node("synthesizer", tool_synthesizer)

    workflow.set_entry_point("planner")

    workflow.add_edge("planner", "executor")

    workflow.add_conditional_edges(
        "executor",
        should_continue_execution,
        {
            "executor": "executor",
            "synthesizer": "synthesizer"
        }
    )

    workflow.add_edge("synthesizer", END)

    return workflow.compile()


# Memory-Augmented Graph
class MemoryAugmentedState(TypedDict):
    """State with memory management"""
    messages: Annotated[list[BaseMessage], operator.add]
    task: str
    short_term_memory: list[str]
    long_term_memory: dict
    context_retrieved: str
    current_step: str
    final_output: str


def memory_retriever(state: MemoryAugmentedState) -> MemoryAugmentedState:
    """Retrieve relevant information from memory"""
    task = state.get("task", "")
    long_term_memory = state.get("long_term_memory", {})

    # Simulate memory retrieval
    retrieved_context = []

    for key, value in long_term_memory.items():
        if any(word in task.lower() for word in key.lower().split()):
            retrieved_context.append(f"{key}: {value}")

    context = " | ".join(retrieved_context) if retrieved_context else "No relevant memory found"

    return {
        "messages": [AIMessage(content=f"Memory retrieved: {len(retrieved_context)} items")],
        "task": task,
        "short_term_memory": state.get("short_term_memory", []),
        "long_term_memory": long_term_memory,
        "context_retrieved": context,
        "current_step": "retrieval_complete",
        "final_output": ""
    }


def memory_augmented_processor(state: MemoryAugmentedState) -> MemoryAugmentedState:
    """Process task with memory context"""
    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.5)

    task = state.get("task", "")
    context = state.get("context_retrieved", "")
    short_term = state.get("short_term_memory", [])

    system_prompt = f"""You are a memory-augmented AI assistant.

Retrieved Context from Long-term Memory:
{context}

Recent Short-term Memory:
{' | '.join(short_term[-5:]) if short_term else 'None'}

Use this context to inform your response.
"""

    messages = [
        SystemMessage(content=system_prompt),
        HumanMessage(content=f"Task: {task}")
    ]

    response = llm.invoke(messages)

    return {
        "messages": [AIMessage(content=response.content)],
        "task": task,
        "short_term_memory": short_term + [f"Processed: {task}"],
        "long_term_memory": state["long_term_memory"],
        "context_retrieved": context,
        "current_step": "processing_complete",
        "final_output": response.content
    }


def memory_updater(state: MemoryAugmentedState) -> MemoryAugmentedState:
    """Update memory with new information"""
    task = state.get("task", "")
    final_output = state.get("final_output", "")
    long_term_memory = state.get("long_term_memory", {})
    short_term_memory = state.get("short_term_memory", [])

    # Update long-term memory with task-output pair
    key = task[:50]  # Use first 50 chars as key
    long_term_memory[key] = final_output[:200]  # Store first 200 chars

    # Prune short-term memory if too large
    if len(short_term_memory) > 10:
        short_term_memory = short_term_memory[-10:]

    return {
        "messages": [AIMessage(content="Memory updated")],
        "task": task,
        "short_term_memory": short_term_memory,
        "long_term_memory": long_term_memory,
        "context_retrieved": state["context_retrieved"],
        "current_step": "memory_updated",
        "final_output": final_output
    }


def create_memory_augmented_graph():
    """Create a memory-augmented graph"""

    workflow = StateGraph(MemoryAugmentedState)

    workflow.add_node("retriever", memory_retriever)
    workflow.add_node("processor", memory_augmented_processor)
    workflow.add_node("updater", memory_updater)

    workflow.set_entry_point("retriever")

    workflow.add_edge("retriever", "processor")
    workflow.add_edge("processor", "updater")
    workflow.add_edge("updater", END)

    return workflow.compile()


# Advanced: Episodic Memory Graph
class EpisodicMemoryState(TypedDict):
    """State with episodic memory"""
    messages: Annotated[list[BaseMessage], operator.add]
    current_task: str
    episodes: list[dict]
    working_memory: list[str]
    semantic_memory: dict
    episodic_memory: list[dict]
    output: str


def episode_encoder(state: EpisodicMemoryState) -> EpisodicMemoryState:
    """Encode current experience as episode"""
    current_task = state.get("current_task", "")

    episode = {
        "task": current_task,
        "timestamp": "2024-01-01",
        "context": state.get("working_memory", [])[-3:],
        "status": "encoded"
    }

    episodic_memory = state.get("episodic_memory", [])
    episodic_memory.append(episode)

    return {
        "messages": [AIMessage(content="Episode encoded")],
        "current_task": current_task,
        "episodes": state.get("episodes", []),
        "working_memory": state.get("working_memory", []),
        "semantic_memory": state.get("semantic_memory", {}),
        "episodic_memory": episodic_memory,
        "output": ""
    }


def episode_retriever(state: EpisodicMemoryState) -> EpisodicMemoryState:
    """Retrieve similar past episodes"""
    current_task = state.get("current_task", "")
    episodic_memory = state.get("episodic_memory", [])

    # Find similar episodes
    similar_episodes = [ep for ep in episodic_memory if current_task[:20] in ep["task"]]

    retrieved_info = f"Found {len(similar_episodes)} similar past episodes"

    return {
        "messages": [AIMessage(content=retrieved_info)],
        "current_task": current_task,
        "episodes": similar_episodes,
        "working_memory": state.get("working_memory", []) + [retrieved_info],
        "semantic_memory": state.get("semantic_memory", {}),
        "episodic_memory": episodic_memory,
        "output": retrieved_info
    }


def create_episodic_memory_graph():
    """Create graph with episodic memory"""

    workflow = StateGraph(EpisodicMemoryState)

    workflow.add_node("encoder", episode_encoder)
    workflow.add_node("retriever", episode_retriever)

    workflow.set_entry_point("encoder")
    workflow.add_edge("encoder", "retriever")
    workflow.add_edge("retriever", END)

    return workflow.compile()


if __name__ == "__main__":
    print("Tool Orchestration and Memory-Augmented Graph Examples\n")

    # Test tool orchestration
    print("1. Tool Orchestration Graph:")
    print("=" * 50)
    tool_graph = create_tool_orchestration_graph()

    tool_state = {
        "messages": [],
        "task": "Research LangGraph and create a summary document",
        "tool_plan": [],
        "tool_results": {},
        "current_tool_index": 0,
        "orchestration_complete": False
    }

    result = tool_graph.invoke(tool_state)
    print(f"Tools executed: {len(result['tool_results'])}")
    print(f"Tool results: {list(result['tool_results'].keys())}")

    # Test memory-augmented graph
    print("\n\n2. Memory-Augmented Graph:")
    print("=" * 50)
    memory_graph = create_memory_augmented_graph()

    memory_state = {
        "messages": [],
        "task": "Explain LangGraph concepts",
        "short_term_memory": ["Previous task: Learn about graphs", "Topic: LangGraph"],
        "long_term_memory": {
            "LangGraph basics": "LangGraph is a framework for building stateful multi-actor applications",
            "Graph concepts": "Graphs consist of nodes and edges representing workflow"
        },
        "context_retrieved": "",
        "current_step": "",
        "final_output": ""
    }

    result = memory_graph.invoke(memory_state)
    print(f"Short-term memory items: {len(result['short_term_memory'])}")
    print(f"Long-term memory items: {len(result['long_term_memory'])}")
    print(f"Output length: {len(result['final_output'])} characters")

    # Test episodic memory
    print("\n\n3. Episodic Memory Graph:")
    print("=" * 50)
    episodic_graph = create_episodic_memory_graph()

    episodic_state = {
        "messages": [],
        "current_task": "Build a LangGraph application",
        "episodes": [],
        "working_memory": ["Context item 1", "Context item 2"],
        "semantic_memory": {},
        "episodic_memory": [
            {"task": "Build a simple graph", "timestamp": "2024-01-01", "context": [], "status": "completed"}
        ],
        "output": ""
    }

    result = episodic_graph.invoke(episodic_state)
    print(f"Total episodes: {len(result['episodic_memory'])}")
    print(f"Output: {result['output']}")
