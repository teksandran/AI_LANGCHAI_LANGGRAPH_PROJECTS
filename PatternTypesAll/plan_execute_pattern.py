"""
Plan-and-Execute Pattern
First plans a series of steps, then executes them sequentially.
"""

from typing import List, Dict, Any
from langchain_openai import ChatOpenAI
from langchain.chains import LLMChain
from langchain.prompts import PromptTemplate
from langchain.tools import Tool
import os

class PlanExecuteAgent:
    """Agent that plans steps and then executes them"""

    def __init__(self, api_key: str = None):
        self.llm = ChatOpenAI(
            temperature=0,
            model="gpt-3.5-turbo",
            api_key=api_key or os.getenv("OPENAI_API_KEY")
        )
        self.setup_tools()

    def setup_tools(self):
        """Setup available tools for execution"""
        self.tools = {
            "search": Tool(
                name="Search",
                func=self._search,
                description="Search for information on a topic"
            ),
            "calculate": Tool(
                name="Calculate",
                func=self._calculate,
                description="Perform mathematical calculations"
            ),
            "analyze": Tool(
                name="Analyze",
                func=self._analyze,
                description="Analyze data or information"
            ),
            "summarize": Tool(
                name="Summarize",
                func=self._summarize,
                description="Summarize information"
            )
        }

    def _search(self, query: str) -> str:
        """Simulated search function"""
        return f"Search results for '{query}': [Simulated data - integrate with real search API]"

    def _calculate(self, expression: str) -> str:
        """Perform calculations"""
        try:
            result = eval(expression)
            return f"Calculation result: {result}"
        except Exception as e:
            return f"Error in calculation: {str(e)}"

    def _analyze(self, data: str) -> str:
        """Analyze data"""
        return f"Analysis of '{data}': [Simulated analysis - integrate with real analysis tools]"

    def _summarize(self, text: str) -> str:
        """Summarize text"""
        return f"Summary of '{text}': [Simulated summary - integrate with real summarization]"

    def create_plan(self, objective: str) -> List[Dict[str, str]]:
        """Create a plan to achieve the objective"""
        planning_prompt = PromptTemplate(
            input_variables=["objective", "tools"],
            template="""You are a planning assistant. Create a detailed step-by-step plan to accomplish the following objective:

Objective: {objective}

Available tools: {tools}

Create a plan with numbered steps. Each step should:
1. Describe what needs to be done
2. Specify which tool to use (if any)
3. Describe what information is needed

Format each step as:
Step X: [Description]
Tool: [Tool name or "None"]
Input: [What input is needed]

Plan:"""
        )

        chain = LLMChain(llm=self.llm, prompt=planning_prompt)
        tools_description = ", ".join(self.tools.keys())

        result = chain.run(objective=objective, tools=tools_description)

        # Parse the plan
        steps = self._parse_plan(result)
        return steps

    def _parse_plan(self, plan_text: str) -> List[Dict[str, str]]:
        """Parse the plan text into structured steps"""
        steps = []
        lines = plan_text.strip().split('\n')
        current_step = {}

        for line in lines:
            line = line.strip()
            if line.startswith('Step'):
                if current_step:
                    steps.append(current_step)
                current_step = {"description": line}
            elif line.startswith('Tool:'):
                current_step["tool"] = line.replace('Tool:', '').strip()
            elif line.startswith('Input:'):
                current_step["input"] = line.replace('Input:', '').strip()

        if current_step:
            steps.append(current_step)

        return steps

    def execute_plan(self, steps: List[Dict[str, str]]) -> List[Dict[str, Any]]:
        """Execute the planned steps"""
        results = []

        for i, step in enumerate(steps, 1):
            print(f"\n{'='*60}")
            print(f"Executing Step {i}")
            print(f"{'='*60}")
            print(f"Description: {step.get('description', 'N/A')}")
            print(f"Tool: {step.get('tool', 'None')}")

            tool_name = step.get('tool', 'None').strip().lower()
            step_input = step.get('input', '')

            # Execute the tool if available
            if tool_name in self.tools:
                try:
                    output = self.tools[tool_name].func(step_input)
                    print(f"Output: {output}")
                    results.append({
                        "step": i,
                        "description": step.get('description'),
                        "tool": tool_name,
                        "output": output,
                        "success": True
                    })
                except Exception as e:
                    error_msg = f"Error executing step: {str(e)}"
                    print(f"Error: {error_msg}")
                    results.append({
                        "step": i,
                        "description": step.get('description'),
                        "tool": tool_name,
                        "output": error_msg,
                        "success": False
                    })
            else:
                # Manual step or no tool needed
                manual_result = f"Manual step completed: {step.get('description')}"
                print(f"Result: {manual_result}")
                results.append({
                    "step": i,
                    "description": step.get('description'),
                    "tool": "manual",
                    "output": manual_result,
                    "success": True
                })

        return results

    def run(self, objective: str) -> Dict[str, Any]:
        """Run the plan-and-execute pattern"""
        print(f"\n{'#'*80}")
        print("PLANNING PHASE")
        print(f"{'#'*80}")
        print(f"Objective: {objective}\n")

        # Create plan
        plan = self.create_plan(objective)

        print("\nGenerated Plan:")
        for i, step in enumerate(plan, 1):
            print(f"\nStep {i}:")
            for key, value in step.items():
                print(f"  {key.capitalize()}: {value}")

        print(f"\n{'#'*80}")
        print("EXECUTION PHASE")
        print(f"{'#'*80}")

        # Execute plan
        results = self.execute_plan(plan)

        # Generate final summary
        print(f"\n{'#'*80}")
        print("SUMMARY")
        print(f"{'#'*80}")
        success_count = sum(1 for r in results if r.get('success'))
        print(f"Completed {success_count}/{len(results)} steps successfully")

        return {
            "objective": objective,
            "plan": plan,
            "execution_results": results,
            "success_rate": success_count / len(results) if results else 0
        }


if __name__ == "__main__":
    # Example usage
    print("=" * 80)
    print("Plan-and-Execute Pattern Example")
    print("=" * 80)

    # Create agent
    agent = PlanExecuteAgent()

    # Example objectives
    objectives = [
        "Research the benefits of electric vehicles, calculate potential savings, and create a summary report",
        "Find information about Python programming, analyze its popularity, and summarize key features"
    ]

    for objective in objectives:
        print(f"\n\n{'*'*80}")
        print(f"NEW TASK: {objective}")
        print(f"{'*'*80}")

        try:
            result = agent.run(objective)
        except Exception as e:
            print(f"Error: {str(e)}")
            print("Note: Make sure to set OPENAI_API_KEY environment variable")
