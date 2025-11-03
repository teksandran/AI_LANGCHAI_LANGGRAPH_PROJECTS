"""
HITL (Human-in-the-Loop) Pattern
Agent collaborates with humans, requesting input at critical decision points.
"""

from typing import Dict, Any, List, Callable, Optional
from langchain_openai import ChatOpenAI
from langchain.prompts import PromptTemplate
from langchain.chains import LLMChain
import os

class HITLAgent:
    """Agent that involves humans in the decision-making loop"""

    def __init__(self, api_key: str = None, auto_approve: bool = False):
        self.llm = ChatOpenAI(
            temperature=0.7,
            model="gpt-3.5-turbo",
            api_key=api_key or os.getenv("OPENAI_API_KEY")
        )
        self.auto_approve = auto_approve
        self.interaction_history = []
        self.human_input_callback: Optional[Callable] = None

    def set_input_callback(self, callback: Callable[[str], str]):
        """Set a callback function for human input (useful for testing or custom UIs)"""
        self.human_input_callback = callback

    def request_human_input(self, prompt: str, context: str = "") -> str:
        """Request input from human"""
        print(f"\n{'='*60}")
        print("HUMAN INPUT REQUIRED")
        print(f"{'='*60}")

        if context:
            print(f"\nContext:\n{context}")

        print(f"\n{prompt}")
        print(f"{'='*60}")

        if self.human_input_callback:
            response = self.human_input_callback(prompt)
        else:
            response = input("\nYour response: ")

        self.interaction_history.append({
            "type": "human_input",
            "prompt": prompt,
            "context": context,
            "response": response
        })

        return response

    def request_approval(self, action: str, reasoning: str = "") -> bool:
        """Request human approval for an action"""
        print(f"\n{'='*60}")
        print("APPROVAL REQUIRED")
        print(f"{'='*60}")
        print(f"\nProposed Action:\n{action}")

        if reasoning:
            print(f"\nReasoning:\n{reasoning}")

        print(f"\n{'='*60}")

        if self.auto_approve:
            print("Auto-approving (auto_approve=True)")
            approved = True
        elif self.human_input_callback:
            response = self.human_input_callback(f"Approve action: {action}? (yes/no)")
            approved = response.lower() in ['yes', 'y', 'approve', 'approved']
        else:
            response = input("\nApprove this action? (yes/no): ")
            approved = response.lower() in ['yes', 'y', 'approve']

        status = "APPROVED" if approved else "REJECTED"
        print(f"\n→ {status}\n")

        self.interaction_history.append({
            "type": "approval_request",
            "action": action,
            "reasoning": reasoning,
            "approved": approved
        })

        return approved

    def analyze_task(self, task: str) -> Dict[str, Any]:
        """Analyze a task and identify decision points"""
        analysis_prompt = PromptTemplate(
            input_variables=["task"],
            template="""Analyze the following task and break it down into steps.
Identify which steps might require human input or approval.

Task: {task}

Provide:
1. A list of steps to complete the task
2. For each step, indicate if it needs human input (INPUT) or approval (APPROVAL) or can be automated (AUTO)
3. Brief reasoning for each classification

Format:
STEP 1: [Description]
TYPE: [INPUT/APPROVAL/AUTO]
REASON: [Why this classification]

STEP 2: [Description]
TYPE: [INPUT/APPROVAL/AUTO]
REASON: [Why this classification]

Analysis:"""
        )

        chain = LLMChain(llm=self.llm, prompt=analysis_prompt)
        result = chain.run(task=task)

        # Parse the analysis
        steps = self._parse_analysis(result)
        return {
            "task": task,
            "steps": steps,
            "raw_analysis": result
        }

    def _parse_analysis(self, text: str) -> List[Dict[str, str]]:
        """Parse analysis into structured steps"""
        steps = []
        lines = text.split('\n')
        current_step = {}

        for line in lines:
            line = line.strip()
            if line.startswith('STEP'):
                if current_step:
                    steps.append(current_step)
                current_step = {"description": line}
            elif line.startswith('TYPE:'):
                current_step["type"] = line.replace('TYPE:', '').strip()
            elif line.startswith('REASON:'):
                current_step["reason"] = line.replace('REASON:', '').strip()

        if current_step:
            steps.append(current_step)

        return steps

    def execute_step(self, step: Dict[str, str], context: Dict[str, Any]) -> Any:
        """Execute a single step with human involvement if needed"""
        step_type = step.get('type', 'AUTO').upper()
        description = step.get('description', 'Unknown step')

        print(f"\n{'='*60}")
        print(f"Executing: {description}")
        print(f"Type: {step_type}")
        print(f"{'='*60}")

        if 'INPUT' in step_type:
            # Request human input
            prompt = f"Please provide input for: {description}"
            context_str = f"Current context: {context}" if context else ""
            human_response = self.request_human_input(prompt, context_str)

            return {
                "step": description,
                "type": "human_input",
                "result": human_response
            }

        elif 'APPROVAL' in step_type:
            # Generate proposed action
            action_prompt = PromptTemplate(
                input_variables=["step", "context"],
                template="""Based on the current task step and context, propose a specific action.

Step: {step}

Context: {context}

Provide a clear, specific action to take.

Proposed Action:"""
            )

            chain = LLMChain(llm=self.llm, prompt=action_prompt)
            proposed_action = chain.run(
                step=description,
                context=str(context)
            )

            # Request approval
            approved = self.request_approval(
                action=proposed_action,
                reasoning=step.get('reason', '')
            )

            if approved:
                # Execute the action (simulated)
                result = f"Executed: {proposed_action}"
            else:
                result = "Action rejected by human"

            return {
                "step": description,
                "type": "approval_required",
                "proposed_action": proposed_action,
                "approved": approved,
                "result": result
            }

        else:  # AUTO
            # Automated execution
            execution_prompt = PromptTemplate(
                input_variables=["step", "context"],
                template="""Execute the following step automatically.

Step: {step}

Context: {context}

Provide the result of executing this step.

Result:"""
            )

            chain = LLMChain(llm=self.llm, prompt=execution_prompt)
            result = chain.run(
                step=description,
                context=str(context)
            )

            print(f"\nAutomated execution result:\n{result[:200]}...")

            return {
                "step": description,
                "type": "automated",
                "result": result
            }

    def run(self, task: str) -> Dict[str, Any]:
        """Run the HITL pattern"""
        print(f"\n{'#'*80}")
        print("HUMAN-IN-THE-LOOP AGENT")
        print(f"{'#'*80}")
        print(f"Task: {task}")
        print(f"Auto-approve: {self.auto_approve}")
        print(f"{'#'*80}\n")

        # Analyze task
        print("Analyzing task...")
        analysis = self.analyze_task(task)

        print(f"\n{'='*60}")
        print(f"TASK BREAKDOWN ({len(analysis['steps'])} steps)")
        print(f"{'='*60}")

        for i, step in enumerate(analysis['steps'], 1):
            print(f"\n{i}. {step.get('description', 'N/A')}")
            print(f"   Type: {step.get('type', 'N/A')}")
            print(f"   Reason: {step.get('reason', 'N/A')[:100]}...")

        # Execute steps
        print(f"\n{'#'*80}")
        print("EXECUTION PHASE")
        print(f"{'#'*80}")

        context = {"task": task}
        results = []

        for i, step in enumerate(analysis['steps'], 1):
            print(f"\n--- Step {i}/{len(analysis['steps'])} ---")

            result = self.execute_step(step, context)
            results.append(result)

            # Update context
            context[f"step_{i}_result"] = result.get('result')

        # Summary
        print(f"\n{'#'*80}")
        print("SUMMARY")
        print(f"{'#'*80}")
        print(f"Total steps: {len(results)}")
        print(f"Human inputs: {len([r for r in results if r['type'] == 'human_input'])}")
        print(f"Approvals requested: {len([r for r in results if r['type'] == 'approval_required'])}")
        print(f"Automated steps: {len([r for r in results if r['type'] == 'automated'])}")
        print(f"Total human interactions: {len(self.interaction_history)}")
        print(f"{'#'*80}\n")

        return {
            "task": task,
            "analysis": analysis,
            "execution_results": results,
            "interaction_history": self.interaction_history
        }


if __name__ == "__main__":
    # Example usage
    print("=" * 80)
    print("Human-in-the-Loop (HITL) Pattern Example")
    print("=" * 80)

    # Example 1: Interactive mode (requires user input)
    print("\n\nEXAMPLE 1: Interactive Mode")
    print("=" * 80)
    print("Note: This example requires user interaction")

    # Create agent with auto-approve for demonstration
    agent = HITLAgent(auto_approve=True)

    # Set up a simple callback for demonstration
    # In real usage, this would be actual user input
    demo_responses = iter([
        "approved",
        "Product Launch Plan v1.0",
        "yes",
        "$50,000"
    ])

    def demo_callback(prompt: str) -> str:
        """Demo callback that simulates user input"""
        try:
            response = next(demo_responses)
            print(f"Simulated user input: {response}")
            return response
        except StopIteration:
            return "yes"

    agent.set_input_callback(demo_callback)

    try:
        result = agent.run(
            task="Create a marketing plan for a new product launch"
        )

        print("\n\nInteraction History:")
        for i, interaction in enumerate(result['interaction_history'], 1):
            print(f"\n{i}. Type: {interaction['type']}")
            if interaction['type'] == 'human_input':
                print(f"   Prompt: {interaction['prompt'][:100]}...")
                print(f"   Response: {interaction['response']}")
            elif interaction['type'] == 'approval_request':
                print(f"   Action: {interaction['action'][:100]}...")
                print(f"   Approved: {interaction['approved']}")

    except Exception as e:
        print(f"Error: {str(e)}")
        print("Note: Make sure to set OPENAI_API_KEY environment variable")
