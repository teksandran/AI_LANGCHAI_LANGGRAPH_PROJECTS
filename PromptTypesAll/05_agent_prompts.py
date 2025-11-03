"""
Agent-Specific Prompt Templates
Demonstrates: ReActPrompt, SupervisorPrompt, ToolUsePrompt, Self-Ask Prompt,
              Tree-of-Thought, Critic/Evaluator, PlanPrompt, ReflectionPrompt
"""

from langchain.prompts import PromptTemplate, ChatPromptTemplate
from langchain_openai import ChatOpenAI
from langchain_core.output_parsers import StrOutputParser
from langchain.agents import AgentExecutor, create_react_agent
from langchain.tools import Tool
from langchain import hub
from typing import List, Dict
import os
from dotenv import load_dotenv

load_dotenv()

# ============================================================================
# 1. ReAct Prompt (Reason + Act)
# ============================================================================

def example_react_prompt():
    """ReAct: Reasoning and Acting in language models"""
    print("\n=== 1. ReAct Prompt (Reason + Act) ===")

    react_template = """Answer the following question by reasoning and using tools when necessary.

You have access to the following tools:
{tools}

Use this format:

Question: the input question you must answer
Thought: you should always think about what to do
Action: the action to take, should be one of [{tool_names}]
Action Input: the input to the action
Observation: the result of the action
... (this Thought/Action/Action Input/Observation can repeat N times)
Thought: I now know the final answer
Final Answer: the final answer to the original input question

Begin!

Question: {input}
Thought: {agent_scratchpad}"""

    prompt = PromptTemplate(
        template=react_template,
        input_variables=["input", "tools", "tool_names", "agent_scratchpad"]
    )

    # Example tools
    tools_description = """
- Calculator: Performs mathematical calculations
- Search: Searches the internet for information
- Wikipedia: Looks up information on Wikipedia
"""

    formatted = prompt.format(
        input="What is the square root of 144 plus 10?",
        tools=tools_description,
        tool_names="Calculator, Search, Wikipedia",
        agent_scratchpad=""
    )

    print(formatted)


# ============================================================================
# 2. Supervisor Prompt (Multi-Agent Coordination)
# ============================================================================

def example_supervisor_prompt():
    """Supervisor prompt for coordinating multiple agents"""
    print("\n=== 2. Supervisor Prompt ===")

    supervisor_template = """You are a supervisor tasked with managing a conversation between the following workers: {members}.

Given the following user request, respond with the worker to act next. Each worker will perform a task and respond with their results and status.

When finished, respond with FINISH.

Available workers:
{worker_descriptions}

Conversation history:
{history}

User request: {request}

Who should act next? (or FINISH if complete):"""

    prompt = PromptTemplate(
        template=supervisor_template,
        input_variables=["members", "worker_descriptions", "history", "request"]
    )

    workers = {
        "Researcher": "Searches for information and gathers data",
        "Coder": "Writes and debugs code",
        "Reviewer": "Reviews code and provides feedback",
        "Tester": "Tests code and reports issues"
    }

    worker_desc = "\n".join([f"- {name}: {desc}" for name, desc in workers.items()])

    formatted = prompt.format(
        members=", ".join(workers.keys()),
        worker_descriptions=worker_desc,
        history="",
        request="Create a Python function to calculate fibonacci numbers"
    )

    print(formatted)


# ============================================================================
# 3. Tool Use Prompt
# ============================================================================

def example_tool_use_prompt():
    """Prompt for effective tool usage"""
    print("\n=== 3. Tool Use Prompt ===")

    tool_use_template = """You are an AI assistant with access to various tools. Use them wisely.

Available Tools:
{tools}

Guidelines:
1. Always think before using a tool
2. Use the most appropriate tool for the task
3. Chain multiple tools if needed
4. Verify tool outputs before proceeding

User Query: {query}

Your reasoning and tool usage:"""

    prompt = PromptTemplate(
        template=tool_use_template,
        input_variables=["tools", "query"]
    )

    tools = """
1. search(query: str) -> str
   Searches the internet and returns relevant information

2. calculate(expression: str) -> float
   Evaluates mathematical expressions

3. get_weather(location: str) -> dict
   Returns weather information for a location

4. send_email(to: str, subject: str, body: str) -> bool
   Sends an email

5. query_database(sql: str) -> list
   Queries the database and returns results
"""

    formatted = prompt.format(
        tools=tools,
        query="What's the weather in New York and email it to john@example.com?"
    )

    print(formatted)


# ============================================================================
# 4. Self-Ask Prompt
# ============================================================================

def example_self_ask_prompt():
    """Self-Ask: Breaking down complex questions"""
    print("\n=== 4. Self-Ask Prompt ===")

    self_ask_template = """Answer the following question by breaking it down into sub-questions.

Use this format:
Question: <the main question>
Are follow up questions needed here: Yes/No
Follow up: <sub-question 1>
Intermediate answer: <answer to sub-question 1>
Follow up: <sub-question 2>
Intermediate answer: <answer to sub-question 2>
...
So the final answer is: <final answer>

Question: {question}
Are follow up questions needed here:"""

    prompt = PromptTemplate(
        template=self_ask_template,
        input_variables=["question"]
    )

    formatted = prompt.format(
        question="Who was the president of the United States when the first iPhone was released?"
    )

    print(formatted)


# ============================================================================
# 5. Tree of Thought Prompt
# ============================================================================

def example_tree_of_thought():
    """Tree of Thought: Exploring multiple reasoning paths"""
    print("\n=== 5. Tree of Thought Prompt ===")

    tot_template = """Solve the following problem using Tree of Thought reasoning.

Problem: {problem}

Generate 3 different approaches to solve this problem:

Approach 1:
Step 1: [First step]
Step 2: [Second step]
...
Evaluation: [How promising is this approach?]

Approach 2:
Step 1: [First step]
Step 2: [Second step]
...
Evaluation: [How promising is this approach?]

Approach 3:
Step 1: [First step]
Step 2: [Second step]
...
Evaluation: [How promising is this approach?]

Best Approach: [Which approach to pursue and why]

Final Solution:
[Detailed solution using the best approach]"""

    prompt = PromptTemplate(
        template=tot_template,
        input_variables=["problem"]
    )

    formatted = prompt.format(
        problem="Design a cache system that handles 10,000 requests per second with 99.9% hit rate"
    )

    print(formatted)


# ============================================================================
# 6. Critic / Evaluator Prompt
# ============================================================================

def example_critic_prompt():
    """Critic prompt for evaluating outputs"""
    print("\n=== 6. Critic / Evaluator Prompt ===")

    critic_template = """You are a critical evaluator. Assess the following solution.

Task: {task}

Proposed Solution:
{solution}

Evaluation Criteria:
1. Correctness: Is the solution correct?
2. Efficiency: Is it efficient?
3. Completeness: Does it handle edge cases?
4. Clarity: Is it well-explained?
5. Best Practices: Does it follow best practices?

Provide your evaluation:

Correctness (1-10): [score]
Analysis: [detailed feedback]

Efficiency (1-10): [score]
Analysis: [detailed feedback]

Completeness (1-10): [score]
Analysis: [detailed feedback]

Clarity (1-10): [score]
Analysis: [detailed feedback]

Best Practices (1-10): [score]
Analysis: [detailed feedback]

Overall Assessment: [summary]

Recommended Improvements:
1. [improvement 1]
2. [improvement 2]
..."""

    prompt = PromptTemplate(
        template=critic_template,
        input_variables=["task", "solution"]
    )

    formatted = prompt.format(
        task="Write a function to find duplicates in a list",
        solution="""def find_duplicates(lst):
    return [x for x in lst if lst.count(x) > 1]"""
    )

    print(formatted)


# ============================================================================
# 7. Plan Prompt
# ============================================================================

def example_plan_prompt():
    """Planning prompt for multi-step tasks"""
    print("\n=== 7. Plan Prompt ===")

    plan_template = """Create a detailed plan to accomplish the following goal.

Goal: {goal}

Context: {context}

Create a step-by-step plan:

Plan Overview:
[Brief overview of the approach]

Step 1: [Title]
- Description: [What to do]
- Expected Output: [What this step produces]
- Dependencies: [What's needed before this step]
- Estimated Time: [Time estimate]

Step 2: [Title]
- Description: [What to do]
- Expected Output: [What this step produces]
- Dependencies: [What's needed before this step]
- Estimated Time: [Time estimate]

...

Success Criteria:
- [How to know if the goal is achieved]

Potential Risks:
- [What could go wrong]

Contingency Plans:
- [Alternative approaches]"""

    prompt = PromptTemplate(
        template=plan_template,
        input_variables=["goal", "context"]
    )

    formatted = prompt.format(
        goal="Build a web scraper to collect product prices from e-commerce sites",
        context="Need to monitor prices for 100 products across 5 different websites daily"
    )

    print(formatted)


# ============================================================================
# 8. Reflection Prompt
# ============================================================================

def example_reflection_prompt():
    """Reflection prompt for self-improvement"""
    print("\n=== 8. Reflection Prompt ===")

    reflection_template = """Reflect on your previous attempt and improve it.

Task: {task}

Previous Attempt:
{previous_attempt}

Reflection Questions:
1. What worked well in my previous attempt?
2. What could be improved?
3. What did I miss or overlook?
4. What feedback did I receive?
5. How can I address the weaknesses?

Reflection:
[Your thoughtful reflection]

Improved Attempt:
[Your improved solution based on reflection]

What Changed:
[Summary of key improvements]"""

    prompt = PromptTemplate(
        template=reflection_template,
        input_variables=["task", "previous_attempt"]
    )

    formatted = prompt.format(
        task="Explain machine learning to a beginner",
        previous_attempt="Machine learning is when computers use algorithms to learn from data."
    )

    print(formatted)


# ============================================================================
# 9. Human-in-the-Loop (HITL) Prompt
# ============================================================================

def example_hitl_prompt():
    """Human-in-the-Loop prompt for critical decisions"""
    print("\n=== 9. Human-in-the-Loop Prompt ===")

    hitl_template = """You are about to perform an action that requires human approval.

Action Type: {action_type}
Description: {description}

Details:
{details}

Potential Impact:
{impact}

Risks:
{risks}

Do you want to proceed with this action?

Options:
1. Approve - Proceed with the action as described
2. Modify - Provide modifications before proceeding
3. Reject - Do not proceed with this action
4. Defer - Get more information before deciding

Please select an option and provide any additional instructions:"""

    prompt = PromptTemplate(
        template=hitl_template,
        input_variables=["action_type", "description", "details", "impact", "risks"]
    )

    formatted = prompt.format(
        action_type="Database Modification",
        description="Delete all user records older than 7 years",
        details="This will affect approximately 15,000 user records",
        impact="Permanent deletion of historical data, reduced storage costs",
        risks="Data loss, potential compliance issues, inability to restore"
    )

    print(formatted)


# ============================================================================
# 10. Goal/Objective Prompt
# ============================================================================

def example_goal_prompt():
    """Goal-oriented prompt for maintaining focus"""
    print("\n=== 10. Goal/Objective Prompt ===")

    goal_template = """You are working towards a specific goal. Stay focused.

Main Goal: {main_goal}

Sub-goals:
{sub_goals}

Current Progress:
{progress}

Next Action:
Based on your goal and current progress, what should you do next?

Action: [Specific next action]
Reasoning: [Why this action moves you toward the goal]
Expected Outcome: [What you expect to achieve]
Goal Alignment: [How this aligns with the main goal]"""

    prompt = PromptTemplate(
        template=goal_template,
        input_variables=["main_goal", "sub_goals", "progress"]
    )

    formatted = prompt.format(
        main_goal="Build a production-ready API service",
        sub_goals="""1. Design API endpoints
2. Implement business logic
3. Add authentication
4. Write tests
5. Deploy to production""",
        progress="""✓ Designed API endpoints
✓ Implemented business logic
⧖ Working on authentication"""
    )

    print(formatted)


# ============================================================================
# Main execution
# ============================================================================

if __name__ == "__main__":
    print("=" * 80)
    print("AGENT-SPECIFIC PROMPT TEMPLATES")
    print("=" * 80)

    # Run examples
    example_react_prompt()
    example_supervisor_prompt()
    example_tool_use_prompt()
    example_self_ask_prompt()
    example_tree_of_thought()
    example_critic_prompt()
    example_plan_prompt()
    example_reflection_prompt()
    example_hitl_prompt()
    example_goal_prompt()

    print("\n" + "=" * 80)
    print("All agent prompt examples completed!")
    print("=" * 80)
