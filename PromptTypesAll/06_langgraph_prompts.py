"""
LangGraph-Specific Prompt Templates
Demonstrates: RouterPrompt (Node-Switch), Meta-Prompt/PolicyPrompt,
              MCPPrompt/RemoteToolPrompt, Multi-Agent Workflows
"""

from typing import Annotated, TypedDict, Literal
from langchain.prompts import ChatPromptTemplate, PromptTemplate
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
from langgraph.graph import StateGraph, END
from langgraph.prebuilt import ToolNode
from pydantic import BaseModel, Field
import os
from dotenv import load_dotenv

load_dotenv()

# ============================================================================
# 1. Router Prompt (Node-Switch) for LangGraph
# ============================================================================

def example_router_prompt():
    """Router prompt to determine which node to execute next"""
    print("\n=== 1. Router Prompt (Node-Switch) ===")

    router_template = """You are a routing agent. Based on the user query, determine which specialist should handle it.

Available specialists:
- technical_support: Handle technical issues, bugs, errors
- sales: Handle pricing, purchases, product information
- general: Handle general questions, greetings, other

User query: {query}

Analyze the query and respond with ONLY the specialist name (technical_support, sales, or general):"""

    router_prompt = PromptTemplate(
        template=router_template,
        input_variables=["query"]
    )

    # Test queries
    test_queries = [
        "My application keeps crashing when I upload files",
        "How much does the enterprise plan cost?",
        "Hello, I'd like to know more about your company"
    ]

    for query in test_queries:
        formatted = router_prompt.format(query=query)
        print(f"\nQuery: {query}")
        print(f"Router prompt:\n{formatted}")


# ============================================================================
# 2. LangGraph State-Based Routing
# ============================================================================

def example_langgraph_state_routing():
    """LangGraph workflow with state-based routing"""
    print("\n=== 2. LangGraph State-Based Routing ===")

    # Define state
    class WorkflowState(TypedDict):
        query: str
        route: str
        response: str
        confidence: float

    # Router prompt
    router_prompt = ChatPromptTemplate.from_messages([
        ("system", """You are a query classifier. Classify queries into one of:
- code_review: Code analysis, bugs, improvements
- feature_request: New features, enhancements
- question: General questions, how-to

Respond with ONLY the category name."""),
        ("human", "{query}")
    ])

    # Node-specific prompts
    code_review_prompt = ChatPromptTemplate.from_messages([
        ("system", "You are a code review expert. Provide detailed, constructive feedback."),
        ("human", "{query}")
    ])

    feature_prompt = ChatPromptTemplate.from_messages([
        ("system", "You are a product manager. Evaluate feature requests and provide implementation insights."),
        ("human", "{query}")
    ])

    question_prompt = ChatPromptTemplate.from_messages([
        ("system", "You are a helpful assistant. Answer questions clearly and concisely."),
        ("human", "{query}")
    ])

    print("State-based routing structure created")
    print("\nRouter Prompt:", router_prompt.messages[0].prompt.template)
    print("\nNode Prompts configured for:")
    print("- Code Review")
    print("- Feature Requests")
    print("- General Questions")


# ============================================================================
# 3. Meta-Prompt / Policy Prompt
# ============================================================================

def example_meta_prompt():
    """Meta-prompt that generates prompts for specific tasks"""
    print("\n=== 3. Meta-Prompt / Policy Prompt ===")

    meta_prompt_template = """You are a prompt engineering expert. Generate an optimal prompt for the following task.

Task Type: {task_type}
Task Description: {task_description}
Target Audience: {audience}
Desired Output Format: {output_format}
Constraints: {constraints}

Generate a prompt that:
1. Clearly defines the role/persona
2. Provides specific instructions
3. Includes output format requirements
4. Handles edge cases
5. Is optimized for {model_name}

Generated Prompt:"""

    meta_prompt = PromptTemplate(
        template=meta_prompt_template,
        input_variables=["task_type", "task_description", "audience",
                        "output_format", "constraints", "model_name"]
    )

    formatted = meta_prompt.format(
        task_type="Code Generation",
        task_description="Generate Python functions with docstrings and type hints",
        audience="Senior developers",
        output_format="Python code with comments",
        constraints="Must follow PEP 8, include error handling",
        model_name="GPT-4"
    )

    print(formatted)


# ============================================================================
# 4. Policy Prompt for Decision Making
# ============================================================================

def example_policy_prompt():
    """Policy prompt for consistent decision-making across agents"""
    print("\n=== 4. Policy Prompt for Agent Decisions ===")

    policy_template = """You are operating under the following policies:

POLICY FRAMEWORK:
{policies}

DECISION CONTEXT:
Current State: {current_state}
Available Actions: {available_actions}
Constraints: {constraints}

EVALUATION CRITERIA:
1. Safety: Does this action comply with safety policies?
2. Efficiency: Is this the most efficient action?
3. User Value: Does this maximize user value?
4. Resource Usage: Is resource usage acceptable?

Based on policies and criteria, select the best action:

Analysis:
[Evaluate each action against policies and criteria]

Decision: [Selected action]
Reasoning: [Why this action aligns with policies]
Risk Assessment: [Any risks or concerns]"""

    policy_prompt = PromptTemplate(
        template=policy_template,
        input_variables=["policies", "current_state", "available_actions", "constraints"]
    )

    policies = """
1. User Privacy: Never share user data without explicit consent
2. Cost Control: Prioritize actions with cost < $1 per request
3. Response Time: Respond within 5 seconds
4. Error Handling: Always provide fallback options
5. Transparency: Inform users when using external services
"""

    formatted = policy_prompt.format(
        policies=policies,
        current_state="User requested data analysis on 10GB dataset",
        available_actions="1) Process locally, 2) Use cloud service, 3) Sample data",
        constraints="Budget: $10, Time: 30 minutes"
    )

    print(formatted)


# ============================================================================
# 5. MCP Prompt / Remote Tool Prompt
# ============================================================================

def example_mcp_prompt():
    """Model Context Protocol prompt for remote tool/service calls"""
    print("\n=== 5. MCP/Remote Tool Prompt ===")

    mcp_template = """You are interfacing with a remote service via MCP (Model Context Protocol).

SERVICE: {service_name}
ENDPOINT: {endpoint}
AUTHENTICATION: {auth_method}

Request Parameters:
{parameters}

Instructions:
1. Validate all parameters before sending
2. Handle authentication properly
3. Parse the response correctly
4. Handle errors gracefully
5. Log the interaction

Prepare the MCP request:

Request Validation:
[Check parameter validity]

Authentication:
[Authentication details]

Request Body:
[Formatted request]

Expected Response Format:
[What to expect back]

Error Handling:
[How to handle potential errors]"""

    mcp_prompt = PromptTemplate(
        template=mcp_template,
        input_variables=["service_name", "endpoint", "auth_method", "parameters"]
    )

    formatted = mcp_prompt.format(
        service_name="WeatherAPI",
        endpoint="https://api.weather.com/v1/forecast",
        auth_method="API Key in header",
        parameters="""- location: "New York, NY"
- days: 7
- units: "imperial"
- include_hourly: true"""
    )

    print(formatted)


# ============================================================================
# 6. LangGraph Multi-Agent Workflow
# ============================================================================

def example_multi_agent_workflow():
    """Complete LangGraph multi-agent workflow with prompts"""
    print("\n=== 6. LangGraph Multi-Agent Workflow ===")

    # Define agent prompts
    researcher_prompt = ChatPromptTemplate.from_messages([
        ("system", """You are a research agent. Your job is to:
1. Gather relevant information
2. Verify sources
3. Summarize findings
4. Pass information to the next agent

Keep responses factual and cite sources."""),
        ("human", "{task}")
    ])

    analyzer_prompt = ChatPromptTemplate.from_messages([
        ("system", """You are an analysis agent. Your job is to:
1. Review research findings
2. Identify patterns and insights
3. Evaluate data quality
4. Generate recommendations

Focus on actionable insights."""),
        ("human", "Research findings:\n{research}\n\nAnalyze this data:")
    ])

    writer_prompt = ChatPromptTemplate.from_messages([
        ("system", """You are a writing agent. Your job is to:
1. Take analysis and research
2. Create clear, engaging content
3. Structure information logically
4. Write for the target audience

Make it professional and accessible."""),
        ("human", "Research:\n{research}\n\nAnalysis:\n{analysis}\n\nWrite a comprehensive report:")
    ])

    print("Multi-Agent Workflow Structure:")
    print("\n1. Researcher Agent")
    print("   - Gathers information")
    print("   - Prompt:", researcher_prompt.messages[0].prompt.template[:100], "...")

    print("\n2. Analyzer Agent")
    print("   - Analyzes research")
    print("   - Prompt:", analyzer_prompt.messages[0].prompt.template[:100], "...")

    print("\n3. Writer Agent")
    print("   - Creates final output")
    print("   - Prompt:", writer_prompt.messages[0].prompt.template[:100], "...")


# ============================================================================
# 7. Conditional Workflow Routing
# ============================================================================

def example_conditional_routing():
    """LangGraph conditional routing based on state"""
    print("\n=== 7. Conditional Workflow Routing ===")

    # Define routing logic prompt
    routing_logic_template = """Based on the current state, determine the next node.

Current State:
- Step: {current_step}
- Data Quality: {data_quality}
- Error Count: {error_count}
- User Approval: {user_approval}

Routing Rules:
1. If error_count > 3: Route to ERROR_HANDLER
2. If data_quality < 0.7: Route to DATA_CLEANER
3. If user_approval == False: Route to HUMAN_REVIEW
4. If current_step == "initial": Route to PROCESSOR
5. If current_step == "processed": Route to VALIDATOR
6. If current_step == "validated": Route to END

Next Node: """

    routing_prompt = PromptTemplate(
        template=routing_logic_template,
        input_variables=["current_step", "data_quality", "error_count", "user_approval"]
    )

    # Example scenarios
    scenarios = [
        {"current_step": "initial", "data_quality": 0.9, "error_count": 0, "user_approval": True},
        {"current_step": "processed", "data_quality": 0.5, "error_count": 1, "user_approval": True},
        {"current_step": "validated", "data_quality": 0.95, "error_count": 0, "user_approval": True},
    ]

    for i, scenario in enumerate(scenarios, 1):
        print(f"\nScenario {i}:")
        formatted = routing_prompt.format(**scenario)
        print(formatted)


# ============================================================================
# 8. Supervisor Pattern with LangGraph
# ============================================================================

def example_supervisor_pattern():
    """Supervisor pattern for coordinating multiple workers"""
    print("\n=== 8. Supervisor Pattern ===")

    supervisor_template = """You are a supervisor coordinating multiple worker agents.

Available Workers:
{workers}

Current Task: {task}
Task Progress: {progress}
Worker Status:
{worker_status}

Decision Framework:
1. Which worker(s) should work on this next?
2. Should workers work in parallel or sequence?
3. Are there any blockers?
4. Do we need human intervention?

Provide your decision:

Next Worker(s): [comma-separated list]
Execution Mode: [parallel/sequential]
Instructions: [specific instructions for each worker]
Estimated Completion: [time estimate]
Blockers: [any issues to address]"""

    supervisor_prompt = PromptTemplate(
        template=supervisor_template,
        input_variables=["workers", "task", "progress", "worker_status"]
    )

    formatted = supervisor_prompt.format(
        workers="""1. DataCollector - Gathers raw data
2. DataProcessor - Cleans and transforms data
3. Analyzer - Performs analysis
4. Reporter - Generates reports""",
        task="Generate monthly sales report with trends",
        progress="30% complete",
        worker_status="""DataCollector: Idle (ready)
DataProcessor: Working (50% done)
Analyzer: Waiting for data
Reporter: Idle (ready)"""
    )

    print(formatted)


# ============================================================================
# 9. Checkpoint and Recovery Prompt
# ============================================================================

def example_checkpoint_prompt():
    """Prompts for checkpointing and recovery in long-running workflows"""
    print("\n=== 9. Checkpoint and Recovery Prompt ===")

    checkpoint_template = """Workflow Checkpoint Assessment

Workflow ID: {workflow_id}
Current Node: {current_node}
Execution Time: {execution_time}
State Data Size: {state_size}

Checkpoint Decision:
- Should we save a checkpoint now?
- What state should be persisted?
- What can be safely discarded?
- Recovery strategy if workflow fails?

Analysis:
[Evaluate whether to checkpoint]

Decision: [YES/NO]
Reasoning: [Why or why not]

If YES:
  State to Persist: [what to save]
  Recovery Point: [where to resume]
  Cleanup Actions: [what to discard]"""

    checkpoint_prompt = PromptTemplate(
        template=checkpoint_template,
        input_variables=["workflow_id", "current_node", "execution_time", "state_size"]
    )

    formatted = checkpoint_prompt.format(
        workflow_id="workflow_12345",
        current_node="data_processing",
        execution_time="25 minutes",
        state_size="150 MB"
    )

    print(formatted)


# ============================================================================
# Main execution
# ============================================================================

if __name__ == "__main__":
    print("=" * 80)
    print("LANGGRAPH-SPECIFIC PROMPT TEMPLATES")
    print("=" * 80)

    # Run examples
    example_router_prompt()
    example_langgraph_state_routing()
    example_meta_prompt()
    example_policy_prompt()
    example_mcp_prompt()
    example_multi_agent_workflow()
    example_conditional_routing()
    example_supervisor_pattern()
    example_checkpoint_prompt()

    print("\n" + "=" * 80)
    print("All LangGraph prompt examples completed!")
    print("=" * 80)
