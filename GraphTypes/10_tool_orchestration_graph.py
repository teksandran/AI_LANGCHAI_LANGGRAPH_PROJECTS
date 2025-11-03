"""
ToolOrchestrationGraph - Intelligent tool selection and execution
Demonstrates: Dynamic tool selection, tool chaining, error handling
"""

from typing import TypedDict, Literal, Callable, Any
from langgraph.graph import StateGraph, END
import json

# Define state
class ToolOrchestrationState(TypedDict):
    query: str
    intent: str
    required_tools: list[str]
    tool_results: dict[str, Any]
    current_tool: str | None
    tool_index: int
    errors: list[str]
    final_answer: str

# Define available tools
def web_search_tool(query: str) -> dict:
    """Simulate web search"""
    return {
        "results": [
            {"title": "Result 1", "snippet": f"Information about {query}..."},
            {"title": "Result 2", "snippet": f"More details on {query}..."}
        ],
        "count": 2
    }

def calculator_tool(expression: str) -> dict:
    """Calculate mathematical expressions"""
    try:
        result = eval(expression, {"__builtins__": {}}, {})
        return {"result": result, "expression": expression}
    except Exception as e:
        return {"error": str(e)}

def weather_tool(location: str) -> dict:
    """Get weather information"""
    # Simulated weather data
    return {
        "location": location,
        "temperature": 72,
        "condition": "Sunny",
        "humidity": 45
    }

def database_tool(query: str) -> dict:
    """Query database"""
    # Simulated database query
    return {
        "records": [
            {"id": 1, "name": "Item A", "value": 100},
            {"id": 2, "name": "Item B", "value": 200}
        ],
        "count": 2
    }

def email_tool(recipient: str, subject: str, body: str) -> dict:
    """Send email"""
    return {
        "status": "sent",
        "recipient": recipient,
        "subject": subject,
        "message_id": "msg_12345"
    }

def calendar_tool(action: str, **kwargs) -> dict:
    """Calendar operations"""
    if action == "check_availability":
        return {"available_slots": ["2PM", "3PM", "4PM"]}
    elif action == "book":
        return {"booking_id": "cal_789", "confirmed": True}
    return {"error": "Unknown action"}

# Tool registry
TOOLS: dict[str, Callable] = {
    "web_search": web_search_tool,
    "calculator": calculator_tool,
    "weather": weather_tool,
    "database": database_tool,
    "email": email_tool,
    "calendar": calendar_tool
}

# Node functions
def intent_analyzer_node(state: ToolOrchestrationState) -> ToolOrchestrationState:
    """Analyze query intent and determine required tools"""
    print(f"\n🎯 INTENT ANALYZER: Analyzing query...")

    query = state["query"].lower()

    # Determine intent and required tools
    required_tools = []
    intent = ""

    if any(word in query for word in ["calculate", "compute", "+", "-", "*", "/"]):
        intent = "calculation"
        required_tools.append("calculator")

    if any(word in query for word in ["weather", "temperature", "forecast"]):
        intent = "weather_query"
        required_tools.append("weather")

    if any(word in query for word in ["search", "find", "look up", "what is"]):
        if not required_tools:  # If not already assigned
            intent = "information_search"
            required_tools.append("web_search")

    if any(word in query for word in ["database", "records", "query"]):
        intent = "data_query"
        required_tools.append("database")

    if "email" in query or "send" in query:
        intent = "communication"
        required_tools.append("email")

    if "calendar" in query or "schedule" in query or "meeting" in query:
        intent = "scheduling"
        required_tools.append("calendar")

    # Handle complex queries requiring multiple tools
    if "weather" in query and "email" in query:
        intent = "weather_notification"
        required_tools = ["weather", "email"]

    if not required_tools:
        intent = "unknown"
        required_tools = ["web_search"]  # Default fallback

    print(f"   Intent: {intent}")
    print(f"   Required tools: {', '.join(required_tools)}")

    return {
        **state,
        "intent": intent,
        "required_tools": required_tools,
        "tool_index": 0,
        "tool_results": {}
    }

def tool_selector_node(state: ToolOrchestrationState) -> ToolOrchestrationState:
    """Select next tool to execute"""
    print(f"\n🔧 TOOL SELECTOR: Selecting next tool...")

    tool_index = state["tool_index"]
    required_tools = state["required_tools"]

    if tool_index < len(required_tools):
        current_tool = required_tools[tool_index]
        print(f"   Selected: {current_tool} ({tool_index + 1}/{len(required_tools)})")
    else:
        current_tool = None
        print(f"   All tools executed")

    return {
        **state,
        "current_tool": current_tool
    }

def tool_executor_node(state: ToolOrchestrationState) -> ToolOrchestrationState:
    """Execute the selected tool"""
    print(f"\n⚙️  TOOL EXECUTOR: Running {state['current_tool']}...")

    current_tool = state["current_tool"]
    query = state["query"]

    # Execute tool with appropriate parameters
    try:
        if current_tool == "calculator":
            # Extract mathematical expression
            import re
            nums = re.findall(r'[\d\+\-\*/\(\)]+', query)
            expression = nums[0] if nums else "0"
            result = TOOLS[current_tool](expression)

        elif current_tool == "weather":
            # Extract location
            words = query.split()
            location_idx = words.index("in") + 1 if "in" in words else -1
            location = words[location_idx] if location_idx > 0 and location_idx < len(words) else "New York"
            result = TOOLS[current_tool](location)

        elif current_tool == "email":
            result = TOOLS[current_tool](
                recipient="user@example.com",
                subject="Automated notification",
                body=query
            )

        elif current_tool == "calendar":
            result = TOOLS[current_tool](action="check_availability")

        else:
            # Default: pass query as-is
            result = TOOLS[current_tool](query)

        print(f"   ✓ Result: {json.dumps(result, indent=2)[:100]}...")

        return {
            **state,
            "tool_results": {
                **state.get("tool_results", {}),
                current_tool: result
            },
            "tool_index": state["tool_index"] + 1
        }

    except Exception as e:
        error_msg = f"Error executing {current_tool}: {str(e)}"
        print(f"   ✗ {error_msg}")

        return {
            **state,
            "errors": state.get("errors", []) + [error_msg],
            "tool_index": state["tool_index"] + 1
        }

def response_synthesizer_node(state: ToolOrchestrationState) -> ToolOrchestrationState:
    """Synthesize final response from tool results"""
    print(f"\n📝 RESPONSE SYNTHESIZER: Generating answer...")

    tool_results = state["tool_results"]
    intent = state["intent"]

    # Synthesize response based on intent and results
    if intent == "calculation" and "calculator" in tool_results:
        calc_result = tool_results["calculator"]
        if "result" in calc_result:
            answer = f"The calculation result is: {calc_result['result']}"
        else:
            answer = f"Calculation error: {calc_result.get('error', 'Unknown error')}"

    elif intent == "weather_query" and "weather" in tool_results:
        weather = tool_results["weather"]
        answer = f"Weather in {weather['location']}: {weather['condition']}, {weather['temperature']}°F"

    elif intent == "weather_notification":
        weather = tool_results.get("weather", {})
        email = tool_results.get("email", {})
        answer = f"Weather: {weather.get('condition', 'N/A')}. Email {email.get('status', 'failed')}"

    elif intent == "data_query" and "database" in tool_results:
        db_result = tool_results["database"]
        answer = f"Found {db_result['count']} records in database"

    elif "web_search" in tool_results:
        search_results = tool_results["web_search"]
        answer = f"Found {search_results['count']} results: {search_results['results'][0]['snippet'][:50]}..."

    else:
        answer = "Unable to generate response from tool results"

    print(f"   Answer: {answer}")

    return {
        **state,
        "final_answer": answer
    }

# Routing functions
def should_execute_more_tools(state: ToolOrchestrationState) -> Literal["execute", "synthesize"]:
    """Check if more tools need to be executed"""
    if state["tool_index"] < len(state["required_tools"]):
        return "execute"
    return "synthesize"

# Build the graph
def create_tool_orchestration_graph() -> StateGraph:
    """Create tool orchestration graph"""
    workflow = StateGraph(ToolOrchestrationState)

    # Add nodes
    workflow.add_node("intent_analyzer", intent_analyzer_node)
    workflow.add_node("tool_selector", tool_selector_node)
    workflow.add_node("tool_executor", tool_executor_node)
    workflow.add_node("response_synthesizer", response_synthesizer_node)

    # Set entry point
    workflow.set_entry_point("intent_analyzer")

    # Add edges
    workflow.add_edge("intent_analyzer", "tool_selector")
    workflow.add_edge("tool_selector", "tool_executor")

    # Conditional routing
    workflow.add_conditional_edges(
        "tool_executor",
        should_execute_more_tools,
        {
            "execute": "tool_selector",
            "synthesize": "response_synthesizer"
        }
    )

    workflow.add_edge("response_synthesizer", END)

    return workflow.compile()

# Example usage
if __name__ == "__main__":
    print("=" * 70)
    print("ToolOrchestrationGraph Example - Dynamic Tool Selection")
    print("=" * 70)

    app = create_tool_orchestration_graph()

    # Test cases
    test_cases = [
        "What is 25 * 4 + 10?",
        "What's the weather in San Francisco?",
        "Search for information about LangGraph",
        "Check weather in Boston and send email notification",
        "Query database for user records"
    ]

    for i, query in enumerate(test_cases, 1):
        print(f"\n{'=' * 70}")
        print(f"Query {i}: {query}")
        print(f"{'=' * 70}")

        initial_state: ToolOrchestrationState = {
            "query": query,
            "intent": "",
            "required_tools": [],
            "tool_results": {},
            "current_tool": None,
            "tool_index": 0,
            "errors": [],
            "final_answer": ""
        }

        final_state = app.invoke(initial_state)

        print(f"\n📊 Summary:")
        print(f"   Intent: {final_state['intent']}")
        print(f"   Tools used: {', '.join(final_state['required_tools'])}")
        print(f"   Answer: {final_state['final_answer']}")
        if final_state['errors']:
            print(f"   Errors: {', '.join(final_state['errors'])}")
