"""
Modern AI Agent Frameworks

A comprehensive implementation of 10 modern AI agent patterns using LangChain and LangGraph.

Categories:
- Core Reasoning: ReAct, Self-Ask, Plan-Execute
- Reflective / Evaluative: Reflection, Critic, Reflexion
- Goal / Planning: Goal-Driven, Tree-of-Thought
- Orchestration / Multi-Agent: Supervisor, Router, HITL
"""

__version__ = "1.0.0"

# Core Reasoning
from .core_reasoning import (
    create_react_agent,
    create_self_ask_agent,
    create_plan_execute_agent,
)

# Reflective / Evaluative
from .reflective import (
    create_reflection_agent,
    create_critic_agent,
    create_reflexion_agent,
)

# Goal / Planning
from .goal_planning import (
    create_goal_driven_agent,
    create_tree_of_thought_agent,
)

# Orchestration / Multi-Agent
from .orchestration import (
    create_supervisor_agent,
    create_router_agent,
    create_hitl_agent,
)

__all__ = [
    # Core Reasoning
    'create_react_agent',
    'create_self_ask_agent',
    'create_plan_execute_agent',
    # Reflective
    'create_reflection_agent',
    'create_critic_agent',
    'create_reflexion_agent',
    # Goal/Planning
    'create_goal_driven_agent',
    'create_tree_of_thought_agent',
    # Orchestration
    'create_supervisor_agent',
    'create_router_agent',
    'create_hitl_agent',
]
