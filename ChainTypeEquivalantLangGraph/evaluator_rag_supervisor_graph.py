"""
Evaluator Graph, RAG Graph, and Supervisor Graph Implementation
Demonstrates evaluation systems, retrieval-augmented generation, and supervisor patterns
"""

from typing import TypedDict, Annotated, Literal
from langgraph.graph import StateGraph, END
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage, SystemMessage
from langchain_openai import ChatOpenAI
import operator


# EVALUATOR GRAPH
class EvaluatorState(TypedDict):
    """State for evaluator pattern"""
    messages: Annotated[list[BaseMessage], operator.add]
    content_to_evaluate: str
    evaluation_criteria: list[str]
    evaluations: dict
    overall_score: float
    passed: bool
    feedback: str


def content_generator(state: EvaluatorState) -> EvaluatorState:
    """Generate content to be evaluated"""
    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.7)

    messages = [
        SystemMessage(content="Generate a short technical explanation."),
        HumanMessage(content="Explain what LangGraph is and its main use cases.")
    ]

    response = llm.invoke(messages)

    return {
        "messages": [AIMessage(content="Content generated")],
        "content_to_evaluate": response.content,
        "evaluation_criteria": state.get("evaluation_criteria", []),
        "evaluations": {},
        "overall_score": 0.0,
        "passed": False,
        "feedback": ""
    }


def accuracy_evaluator(state: EvaluatorState) -> EvaluatorState:
    """Evaluate content accuracy"""
    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)

    content = state.get("content_to_evaluate", "")

    messages = [
        SystemMessage(content="Evaluate the technical accuracy of the content. Score 0-10."),
        HumanMessage(content=f"Content:\n{content}\n\nProvide accuracy score and brief explanation:")
    ]

    response = llm.invoke(messages)

    # Extract score (simplified)
    score = 7.5  # Default
    try:
        for word in response.content.split():
            if '/' in word or (word.replace('.', '').isdigit() and float(word) <= 10):
                score = float(word.split('/')[0]) if '/' in word else float(word)
                break
    except:
        pass

    evaluations = state.get("evaluations", {})
    evaluations["accuracy"] = {"score": score, "feedback": response.content}

    return {
        "messages": [AIMessage(content=f"Accuracy evaluated: {score}/10")],
        "content_to_evaluate": content,
        "evaluation_criteria": state["evaluation_criteria"],
        "evaluations": evaluations,
        "overall_score": state.get("overall_score", 0.0),
        "passed": state.get("passed", False),
        "feedback": state.get("feedback", "")
    }


def completeness_evaluator(state: EvaluatorState) -> EvaluatorState:
    """Evaluate content completeness"""
    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)

    content = state.get("content_to_evaluate", "")

    messages = [
        SystemMessage(content="Evaluate the completeness of the content. Score 0-10."),
        HumanMessage(content=f"Content:\n{content}\n\nProvide completeness score:")
    ]

    response = llm.invoke(messages)

    score = 8.0
    try:
        for word in response.content.split():
            if '/' in word or (word.replace('.', '').isdigit() and float(word) <= 10):
                score = float(word.split('/')[0]) if '/' in word else float(word)
                break
    except:
        pass

    evaluations = state.get("evaluations", {})
    evaluations["completeness"] = {"score": score, "feedback": response.content}

    return {
        "messages": [AIMessage(content=f"Completeness evaluated: {score}/10")],
        "content_to_evaluate": state["content_to_evaluate"],
        "evaluation_criteria": state["evaluation_criteria"],
        "evaluations": evaluations,
        "overall_score": state.get("overall_score", 0.0),
        "passed": state.get("passed", False),
        "feedback": state.get("feedback", "")
    }


def clarity_evaluator(state: EvaluatorState) -> EvaluatorState:
    """Evaluate content clarity"""
    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)

    content = state.get("content_to_evaluate", "")

    messages = [
        SystemMessage(content="Evaluate the clarity and readability. Score 0-10."),
        HumanMessage(content=f"Content:\n{content}\n\nProvide clarity score:")
    ]

    response = llm.invoke(messages)

    score = 8.5
    try:
        for word in response.content.split():
            if '/' in word or (word.replace('.', '').isdigit() and float(word) <= 10):
                score = float(word.split('/')[0]) if '/' in word else float(word)
                break
    except:
        pass

    evaluations = state.get("evaluations", {})
    evaluations["clarity"] = {"score": score, "feedback": response.content}

    # Calculate overall score
    scores = [eval_data["score"] for eval_data in evaluations.values()]
    overall_score = sum(scores) / len(scores) if scores else 0.0

    passed = overall_score >= 7.0

    return {
        "messages": [AIMessage(content=f"Clarity evaluated: {score}/10. Overall: {overall_score:.1f}/10")],
        "content_to_evaluate": state["content_to_evaluate"],
        "evaluation_criteria": state["evaluation_criteria"],
        "evaluations": evaluations,
        "overall_score": overall_score,
        "passed": passed,
        "feedback": f"Overall score: {overall_score:.1f}/10. {'PASSED' if passed else 'NEEDS IMPROVEMENT'}"
    }


def create_evaluator_graph():
    """Create an evaluator graph"""

    workflow = StateGraph(EvaluatorState)

    workflow.add_node("generator", content_generator)
    workflow.add_node("accuracy", accuracy_evaluator)
    workflow.add_node("completeness", completeness_evaluator)
    workflow.add_node("clarity", clarity_evaluator)

    workflow.set_entry_point("generator")

    # Sequential evaluation
    workflow.add_edge("generator", "accuracy")
    workflow.add_edge("accuracy", "completeness")
    workflow.add_edge("completeness", "clarity")
    workflow.add_edge("clarity", END)

    return workflow.compile()


# RAG (Retrieval-Augmented Generation) GRAPH
class RAGState(TypedDict):
    """State for RAG pattern"""
    messages: Annotated[list[BaseMessage], operator.add]
    query: str
    retrieved_docs: list[str]
    context: str
    generated_response: str
    sources: list[str]


def retriever_node(state: RAGState) -> RAGState:
    """Retrieve relevant documents"""
    query = state.get("query", "")

    # Simulate vector database retrieval
    mock_knowledge_base = [
        "LangGraph is a library for building stateful, multi-actor applications with LLMs, using graphs.",
        "In LangGraph, nodes represent computations and edges represent data flow between nodes.",
        "StateGraph is the main abstraction in LangGraph for defining cyclical graphs.",
        "LangGraph supports conditional edges, which allow dynamic routing based on state.",
        "You can use LangGraph to build agents, chatbots, and complex AI workflows.",
        "ReAct pattern combines reasoning and acting in an iterative loop.",
        "Plan-and-Execute pattern separates planning from execution for complex tasks."
    ]

    # Simple retrieval: find docs containing query keywords
    query_words = query.lower().split()
    retrieved = []
    sources = []

    for i, doc in enumerate(mock_knowledge_base):
        if any(word in doc.lower() for word in query_words):
            retrieved.append(doc)
            sources.append(f"Document_{i}")

        if len(retrieved) >= 3:  # Top 3 docs
            break

    if not retrieved:
        retrieved = mock_knowledge_base[:2]
        sources = ["Document_0", "Document_1"]

    context = "\n\n".join(retrieved)

    return {
        "messages": [AIMessage(content=f"Retrieved {len(retrieved)} relevant documents")],
        "query": query,
        "retrieved_docs": retrieved,
        "context": context,
        "generated_response": "",
        "sources": sources
    }


def rag_generator(state: RAGState) -> RAGState:
    """Generate response using retrieved context"""
    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.3)

    query = state.get("query", "")
    context = state.get("context", "")

    system_prompt = f"""You are a helpful assistant. Use the provided context to answer the question.
If the answer is not in the context, say so.

Context:
{context}
"""

    messages = [
        SystemMessage(content=system_prompt),
        HumanMessage(content=f"Question: {query}")
    ]

    response = llm.invoke(messages)

    return {
        "messages": [AIMessage(content="Response generated using RAG")],
        "query": query,
        "retrieved_docs": state["retrieved_docs"],
        "context": context,
        "generated_response": response.content,
        "sources": state["sources"]
    }


def citation_adder(state: RAGState) -> RAGState:
    """Add citations to the response"""
    response = state.get("generated_response", "")
    sources = state.get("sources", [])

    cited_response = f"{response}\n\nSources: {', '.join(sources)}"

    return {
        "messages": [AIMessage(content="Citations added")],
        "query": state["query"],
        "retrieved_docs": state["retrieved_docs"],
        "context": state["context"],
        "generated_response": cited_response,
        "sources": sources
    }


def create_rag_graph():
    """Create a RAG graph"""

    workflow = StateGraph(RAGState)

    workflow.add_node("retriever", retriever_node)
    workflow.add_node("generator", rag_generator)
    workflow.add_node("citation", citation_adder)

    workflow.set_entry_point("retriever")

    workflow.add_edge("retriever", "generator")
    workflow.add_edge("generator", "citation")
    workflow.add_edge("citation", END)

    return workflow.compile()


# SUPERVISOR GRAPH
class SupervisorState(TypedDict):
    """State for supervisor pattern"""
    messages: Annotated[list[BaseMessage], operator.add]
    task: str
    assigned_worker: str
    worker_outputs: dict
    supervisor_decision: str
    task_complete: bool
    final_result: str


def supervisor_node(state: SupervisorState) -> SupervisorState:
    """Supervisor assigns tasks to workers"""
    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)

    task = state.get("task", "")
    worker_outputs = state.get("worker_outputs", {})

    if not worker_outputs:
        # Initial assignment
        system_prompt = """You are a supervisor managing specialized workers:
- researcher: Gathers information and data
- analyst: Analyzes data and provides insights
- writer: Creates written content
- reviewer: Reviews and validates work

Which worker should handle this task first? Respond with just the worker name."""

        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=f"Task: {task}")
        ]

        response = llm.invoke(messages)
        assigned = response.content.strip().lower()

        if assigned not in ["researcher", "analyst", "writer", "reviewer"]:
            assigned = "researcher"

        return {
            "messages": [AIMessage(content=f"[Supervisor] Assigned to {assigned}")],
            "task": task,
            "assigned_worker": assigned,
            "worker_outputs": {},
            "supervisor_decision": f"assign_{assigned}",
            "task_complete": False,
            "final_result": ""
        }
    else:
        # Decide next step based on worker outputs
        completed_workers = list(worker_outputs.keys())

        system_prompt = f"""Workers completed so far: {completed_workers}
Decide: continue (assign to next worker) or finish (task complete)
Respond with: CONTINUE:worker_name or FINISH"""

        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=f"Task: {task}\n\nOutputs: {worker_outputs}")
        ]

        response = llm.invoke(messages)
        decision = response.content.strip().upper()

        if "FINISH" in decision:
            # Compile final result
            final_result = "\n\n".join([f"{k}: {v}" for k, v in worker_outputs.items()])

            return {
                "messages": [AIMessage(content="[Supervisor] Task complete")],
                "task": task,
                "assigned_worker": "",
                "worker_outputs": worker_outputs,
                "supervisor_decision": "finish",
                "task_complete": True,
                "final_result": final_result
            }
        else:
            # Assign to next worker
            next_worker = "writer"  # Default
            if ":" in decision:
                next_worker = decision.split(":")[1].strip().lower()

            return {
                "messages": [AIMessage(content=f"[Supervisor] Assigned to {next_worker}")],
                "task": task,
                "assigned_worker": next_worker,
                "worker_outputs": worker_outputs,
                "supervisor_decision": f"assign_{next_worker}",
                "task_complete": False,
                "final_result": ""
            }


def researcher_worker(state: SupervisorState) -> SupervisorState:
    """Researcher worker"""
    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.3)

    messages = [
        SystemMessage(content="You are a researcher. Gather relevant information."),
        HumanMessage(content=f"Research: {state['task']}")
    ]

    response = llm.invoke(messages)

    worker_outputs = state.get("worker_outputs", {})
    worker_outputs["researcher"] = response.content

    return {
        "messages": [AIMessage(content="[Researcher] Research complete")],
        "task": state["task"],
        "assigned_worker": "",
        "worker_outputs": worker_outputs,
        "supervisor_decision": "",
        "task_complete": False,
        "final_result": ""
    }


def analyst_worker(state: SupervisorState) -> SupervisorState:
    """Analyst worker"""
    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.3)

    research = state.get("worker_outputs", {}).get("researcher", "")

    messages = [
        SystemMessage(content="You are an analyst. Analyze the information."),
        HumanMessage(content=f"Analyze: {state['task']}\n\nResearch: {research}")
    ]

    response = llm.invoke(messages)

    worker_outputs = state.get("worker_outputs", {})
    worker_outputs["analyst"] = response.content

    return {
        "messages": [AIMessage(content="[Analyst] Analysis complete")],
        "task": state["task"],
        "assigned_worker": "",
        "worker_outputs": worker_outputs,
        "supervisor_decision": "",
        "task_complete": False,
        "final_result": ""
    }


def writer_worker(state: SupervisorState) -> SupervisorState:
    """Writer worker"""
    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.5)

    outputs = state.get("worker_outputs", {})

    messages = [
        SystemMessage(content="You are a writer. Create content based on provided information."),
        HumanMessage(content=f"Write about: {state['task']}\n\nAvailable info: {outputs}")
    ]

    response = llm.invoke(messages)

    worker_outputs = state.get("worker_outputs", {})
    worker_outputs["writer"] = response.content

    return {
        "messages": [AIMessage(content="[Writer] Writing complete")],
        "task": state["task"],
        "assigned_worker": "",
        "worker_outputs": worker_outputs,
        "supervisor_decision": "",
        "task_complete": False,
        "final_result": ""
    }


def reviewer_worker(state: SupervisorState) -> SupervisorState:
    """Reviewer worker"""
    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.2)

    outputs = state.get("worker_outputs", {})

    messages = [
        SystemMessage(content="You are a reviewer. Review all work and provide final validation."),
        HumanMessage(content=f"Review work for: {state['task']}\n\nWork done: {outputs}")
    ]

    response = llm.invoke(messages)

    worker_outputs = state.get("worker_outputs", {})
    worker_outputs["reviewer"] = response.content

    return {
        "messages": [AIMessage(content="[Reviewer] Review complete")],
        "task": state["task"],
        "assigned_worker": "",
        "worker_outputs": worker_outputs,
        "supervisor_decision": "",
        "task_complete": False,
        "final_result": ""
    }


def route_to_worker(state: SupervisorState) -> Literal["researcher", "analyst", "writer", "reviewer", "supervisor", "end"]:
    """Route to appropriate worker or back to supervisor"""
    decision = state.get("supervisor_decision", "")

    if state.get("task_complete", False):
        return "end"

    if "assign_researcher" in decision:
        return "researcher"
    elif "assign_analyst" in decision:
        return "analyst"
    elif "assign_writer" in decision:
        return "writer"
    elif "assign_reviewer" in decision:
        return "reviewer"
    elif decision == "finish":
        return "end"
    else:
        return "supervisor"


def create_supervisor_graph():
    """Create a supervisor graph"""

    workflow = StateGraph(SupervisorState)

    workflow.add_node("supervisor", supervisor_node)
    workflow.add_node("researcher", researcher_worker)
    workflow.add_node("analyst", analyst_worker)
    workflow.add_node("writer", writer_worker)
    workflow.add_node("reviewer", reviewer_worker)

    workflow.set_entry_point("supervisor")

    # Supervisor routes to workers
    workflow.add_conditional_edges(
        "supervisor",
        route_to_worker,
        {
            "researcher": "researcher",
            "analyst": "analyst",
            "writer": "writer",
            "reviewer": "reviewer",
            "end": END
        }
    )

    # Workers return to supervisor
    workflow.add_edge("researcher", "supervisor")
    workflow.add_edge("analyst", "supervisor")
    workflow.add_edge("writer", "supervisor")
    workflow.add_edge("reviewer", "supervisor")

    return workflow.compile()


if __name__ == "__main__":
    print("Evaluator, RAG, and Supervisor Graph Examples\n")

    # Test Evaluator Graph
    print("1. Evaluator Graph:")
    print("=" * 50)
    evaluator_graph = create_evaluator_graph()

    eval_state = {
        "messages": [],
        "content_to_evaluate": "",
        "evaluation_criteria": ["accuracy", "completeness", "clarity"],
        "evaluations": {},
        "overall_score": 0.0,
        "passed": False,
        "feedback": ""
    }

    result = evaluator_graph.invoke(eval_state)
    print(f"Overall Score: {result['overall_score']:.1f}/10")
    print(f"Passed: {result['passed']}")
    print(f"Evaluations: {list(result['evaluations'].keys())}")

    # Test RAG Graph
    print("\n\n2. RAG Graph:")
    print("=" * 50)
    rag_graph = create_rag_graph()

    rag_state = {
        "messages": [],
        "query": "What is LangGraph and how does it work?",
        "retrieved_docs": [],
        "context": "",
        "generated_response": "",
        "sources": []
    }

    result = rag_graph.invoke(rag_state)
    print(f"Query: {result['query']}")
    print(f"Retrieved docs: {len(result['retrieved_docs'])}")
    print(f"Response (first 200 chars): {result['generated_response'][:200]}...")

    # Test Supervisor Graph
    print("\n\n3. Supervisor Graph:")
    print("=" * 50)
    supervisor_graph = create_supervisor_graph()

    supervisor_state = {
        "messages": [],
        "task": "Create a technical guide about building agents with LangGraph",
        "assigned_worker": "",
        "worker_outputs": {},
        "supervisor_decision": "",
        "task_complete": False,
        "final_result": ""
    }

    result = supervisor_graph.invoke(supervisor_state)
    print(f"Task Complete: {result['task_complete']}")
    print(f"Workers involved: {list(result['worker_outputs'].keys())}")
    print(f"Final result length: {len(result.get('final_result', ''))} characters")
