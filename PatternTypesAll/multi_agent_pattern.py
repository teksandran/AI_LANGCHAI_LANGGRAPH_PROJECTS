"""
Multi-Agent (Agent-to-Agent) Pattern
Multiple specialized agents collaborate to solve complex tasks.
"""

from typing import List, Dict, Any, Optional
from langchain_openai import ChatOpenAI
from langchain.prompts import PromptTemplate
from langchain.chains import LLMChain
from langchain.schema import HumanMessage, SystemMessage
import os
from datetime import datetime

class Agent:
    """Base agent class"""

    def __init__(self, name: str, role: str, expertise: str, api_key: str = None):
        self.name = name
        self.role = role
        self.expertise = expertise
        self.llm = ChatOpenAI(
            temperature=0.7,
            model="gpt-3.5-turbo",
            api_key=api_key or os.getenv("OPENAI_API_KEY")
        )
        self.message_history = []

    def process(self, task: str, context: Dict[str, Any] = None) -> str:
        """Process a task given the context"""
        system_msg = f"""You are {self.name}, a {self.role}.
Your expertise: {self.expertise}

Process the following task according to your role and expertise."""

        context_str = ""
        if context:
            context_str = "\n\nContext from other agents:\n"
            for key, value in context.items():
                context_str += f"- {key}: {value}\n"

        messages = [
            SystemMessage(content=system_msg),
            HumanMessage(content=f"{task}{context_str}")
        ]

        response = self.llm(messages)
        result = response.content

        # Store in history
        self.message_history.append({
            "timestamp": datetime.now().isoformat(),
            "task": task,
            "response": result
        })

        return result

    def __str__(self):
        return f"Agent({self.name} - {self.role})"


class Orchestrator:
    """Orchestrates communication between agents"""

    def __init__(self, api_key: str = None):
        self.agents: Dict[str, Agent] = {}
        self.llm = ChatOpenAI(
            temperature=0.3,
            model="gpt-3.5-turbo",
            api_key=api_key or os.getenv("OPENAI_API_KEY")
        )
        self.conversation_history = []

    def add_agent(self, agent: Agent):
        """Add an agent to the system"""
        self.agents[agent.name] = agent
        print(f"✓ Added agent: {agent.name} ({agent.role})")

    def route_task(self, task: str) -> str:
        """Determine which agent should handle a task"""
        agent_descriptions = "\n".join([
            f"- {name}: {agent.role} (Expertise: {agent.expertise})"
            for name, agent in self.agents.items()
        ])

        routing_prompt = PromptTemplate(
            input_variables=["task", "agents"],
            template="""You are a task router. Given a task and a list of available agents,
determine which agent is best suited to handle the task.

Available agents:
{agents}

Task: {task}

Respond with ONLY the agent name, nothing else.

Best agent:"""
        )

        chain = LLMChain(llm=self.llm, prompt=routing_prompt)
        result = chain.run(task=task, agents=agent_descriptions)

        agent_name = result.strip()

        # Find closest matching agent name
        for name in self.agents.keys():
            if name.lower() in agent_name.lower():
                return name

        # Default to first agent if no match
        return list(self.agents.keys())[0] if self.agents else None

    def coordinate(self, main_task: str, workflow: List[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Coordinate agents to complete a task

        Args:
            main_task: The main task to accomplish
            workflow: Optional predefined workflow [{"agent": "name", "task": "..."}]
                     If not provided, will auto-route tasks
        """
        print(f"\n{'#'*80}")
        print("MULTI-AGENT COLLABORATION")
        print(f"{'#'*80}")
        print(f"Main Task: {main_task}")
        print(f"Available Agents: {len(self.agents)}")
        print(f"{'#'*80}\n")

        results = {}
        context = {}

        if workflow:
            # Execute predefined workflow
            for i, step in enumerate(workflow, 1):
                agent_name = step["agent"]
                task = step["task"]

                print(f"\n{'='*60}")
                print(f"STEP {i}: {agent_name}")
                print(f"{'='*60}")
                print(f"Task: {task}")

                if agent_name in self.agents:
                    agent = self.agents[agent_name]
                    result = agent.process(task, context)

                    print(f"\nResponse from {agent_name}:")
                    print("-" * 60)
                    print(result[:500] + ("..." if len(result) > 500 else ""))
                    print("-" * 60)

                    results[agent_name] = result
                    context[agent_name] = result

                    self.conversation_history.append({
                        "step": i,
                        "agent": agent_name,
                        "task": task,
                        "result": result
                    })
                else:
                    print(f"⚠ Warning: Agent '{agent_name}' not found")

        else:
            # Auto-route tasks
            print("Auto-routing task to appropriate agent...\n")
            agent_name = self.route_task(main_task)

            if agent_name:
                print(f"Selected Agent: {agent_name}\n")
                agent = self.agents[agent_name]
                result = agent.process(main_task, context)

                print(f"Response from {agent_name}:")
                print("-" * 60)
                print(result)
                print("-" * 60)

                results[agent_name] = result

        # Generate summary
        print(f"\n{'#'*80}")
        print("COLLABORATION SUMMARY")
        print(f"{'#'*80}")
        print(f"Agents involved: {len(results)}")
        print(f"Steps completed: {len(self.conversation_history)}")

        for agent_name in results.keys():
            print(f"\n{agent_name}:")
            print(f"  Messages: {len(self.agents[agent_name].message_history)}")

        print(f"\n{'#'*80}\n")

        return {
            "main_task": main_task,
            "results": results,
            "conversation_history": self.conversation_history,
            "agents_used": list(results.keys())
        }


class MultiAgentSystem:
    """Complete multi-agent system with predefined agent types"""

    def __init__(self, api_key: str = None):
        self.orchestrator = Orchestrator(api_key=api_key)
        self.api_key = api_key
        self._setup_default_agents()

    def _setup_default_agents(self):
        """Setup commonly used agents"""
        agents = [
            Agent(
                name="Researcher",
                role="Research Specialist",
                expertise="Finding and analyzing information, conducting research, and providing detailed insights",
                api_key=self.api_key
            ),
            Agent(
                name="Analyst",
                role="Data Analyst",
                expertise="Analyzing data, identifying patterns, and providing data-driven recommendations",
                api_key=self.api_key
            ),
            Agent(
                name="Writer",
                role="Content Writer",
                expertise="Creating clear, engaging written content, reports, and documentation",
                api_key=self.api_key
            ),
            Agent(
                name="Critic",
                role="Quality Reviewer",
                expertise="Evaluating work quality, identifying issues, and suggesting improvements",
                api_key=self.api_key
            ),
            Agent(
                name="Planner",
                role="Strategic Planner",
                expertise="Creating plans, defining strategies, and organizing tasks",
                api_key=self.api_key
            )
        ]

        for agent in agents:
            self.orchestrator.add_agent(agent)

    def run(self, task: str, workflow: List[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Run the multi-agent system"""
        return self.orchestrator.coordinate(task, workflow)


if __name__ == "__main__":
    # Example usage
    print("=" * 80)
    print("Multi-Agent (A2A) Pattern Example")
    print("=" * 80)

    # Create multi-agent system
    system = MultiAgentSystem()

    # Example 1: Auto-routing
    print("\n\nEXAMPLE 1: Auto-routing")
    print("=" * 80)

    try:
        result1 = system.run(
            task="Analyze the benefits of remote work and write a brief summary"
        )
    except Exception as e:
        print(f"Error: {str(e)}")
        print("Note: Make sure to set OPENAI_API_KEY environment variable")

    # Example 2: Predefined workflow
    print("\n\nEXAMPLE 2: Predefined workflow")
    print("=" * 80)

    workflow = [
        {
            "agent": "Planner",
            "task": "Create a plan for launching a new mobile app"
        },
        {
            "agent": "Researcher",
            "task": "Research the mobile app market and competition"
        },
        {
            "agent": "Analyst",
            "task": "Analyze the research findings and identify key opportunities"
        },
        {
            "agent": "Writer",
            "task": "Write an executive summary based on the analysis"
        },
        {
            "agent": "Critic",
            "task": "Review the executive summary and provide feedback"
        }
    ]

    try:
        result2 = system.run(
            task="Launch strategy for new mobile app",
            workflow=workflow
        )

        print("\n\nFINAL DELIVERABLE:")
        print("=" * 80)
        print(result2['results'].get('Writer', 'N/A'))

    except Exception as e:
        print(f"Error: {str(e)}")
        print("Note: Make sure to set OPENAI_API_KEY environment variable")
