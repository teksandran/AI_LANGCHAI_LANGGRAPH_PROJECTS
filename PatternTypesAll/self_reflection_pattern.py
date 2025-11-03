"""
Self-Reflection Pattern
Agent generates output, critiques it, and iteratively improves it.
"""

from typing import Dict, List, Any
from langchain_openai import ChatOpenAI
from langchain.prompts import PromptTemplate
from langchain.chains import LLMChain
import os

class SelfReflectionAgent:
    """Agent that generates, reflects, and improves outputs iteratively"""

    def __init__(self, api_key: str = None, max_iterations: int = 3):
        self.llm = ChatOpenAI(
            temperature=0.7,
            model="gpt-3.5-turbo",
            api_key=api_key or os.getenv("OPENAI_API_KEY")
        )
        self.max_iterations = max_iterations
        self.history = []

    def generate(self, task: str, context: str = "") -> str:
        """Generate initial response to the task"""
        generation_prompt = PromptTemplate(
            input_variables=["task", "context"],
            template="""Generate a response to the following task:

Task: {task}

{context}

Response:"""
        )

        chain = LLMChain(llm=self.llm, prompt=generation_prompt)
        response = chain.run(task=task, context=context)
        return response.strip()

    def reflect(self, task: str, response: str) -> Dict[str, Any]:
        """Reflect on the generated response and provide critique"""
        reflection_prompt = PromptTemplate(
            input_variables=["task", "response"],
            template="""You are a critical reviewer. Analyze the following response to a task.

Task: {task}

Response to Review:
{response}

Provide a detailed critique covering:
1. Strengths: What is good about this response?
2. Weaknesses: What could be improved?
3. Missing Elements: What important aspects are missing?
4. Quality Score: Rate the response from 1-10
5. Suggestions: Specific improvements to make

Format your response as:
STRENGTHS:
[Your analysis]

WEAKNESSES:
[Your analysis]

MISSING ELEMENTS:
[Your analysis]

QUALITY SCORE: [X/10]

SUGGESTIONS:
[Your specific suggestions]

Critique:"""
        )

        chain = LLMChain(llm=self.llm, prompt=reflection_prompt)
        critique = chain.run(task=task, response=response)

        # Parse the critique
        parsed_critique = self._parse_critique(critique)
        return parsed_critique

    def _parse_critique(self, critique: str) -> Dict[str, Any]:
        """Parse the critique into structured format"""
        sections = {
            "strengths": "",
            "weaknesses": "",
            "missing_elements": "",
            "quality_score": 0,
            "suggestions": "",
            "full_critique": critique
        }

        lines = critique.split('\n')
        current_section = None

        for line in lines:
            line_upper = line.strip().upper()
            if line_upper.startswith('STRENGTHS:'):
                current_section = 'strengths'
                sections[current_section] = line.replace('STRENGTHS:', '').strip()
            elif line_upper.startswith('WEAKNESSES:'):
                current_section = 'weaknesses'
                sections[current_section] = line.replace('WEAKNESSES:', '').strip()
            elif line_upper.startswith('MISSING ELEMENTS:'):
                current_section = 'missing_elements'
                sections[current_section] = line.replace('MISSING ELEMENTS:', '').strip()
            elif line_upper.startswith('QUALITY SCORE:'):
                current_section = None
                score_text = line.replace('QUALITY SCORE:', '').strip()
                try:
                    # Extract number from formats like "7/10" or "7"
                    score = int(score_text.split('/')[0].strip())
                    sections['quality_score'] = score
                except:
                    sections['quality_score'] = 5  # Default score
            elif line_upper.startswith('SUGGESTIONS:'):
                current_section = 'suggestions'
                sections[current_section] = line.replace('SUGGESTIONS:', '').strip()
            elif current_section and line.strip():
                sections[current_section] += ' ' + line.strip()

        return sections

    def improve(self, task: str, response: str, critique: Dict[str, Any]) -> str:
        """Improve the response based on critique"""
        improvement_prompt = PromptTemplate(
            input_variables=["task", "response", "critique"],
            template="""Improve the following response based on the critique provided.

Original Task: {task}

Previous Response:
{response}

Critique:
{critique}

Generate an improved response that addresses the weaknesses and incorporates the suggestions.

Improved Response:"""
        )

        chain = LLMChain(llm=self.llm, prompt=improvement_prompt)
        improved_response = chain.run(
            task=task,
            response=response,
            critique=critique['full_critique']
        )
        return improved_response.strip()

    def run(self, task: str, quality_threshold: int = 8) -> Dict[str, Any]:
        """
        Run the self-reflection loop

        Args:
            task: The task to complete
            quality_threshold: Stop when quality score reaches this threshold

        Returns:
            Dictionary containing final response and iteration history
        """
        print(f"\n{'#'*80}")
        print("SELF-REFLECTION AGENT")
        print(f"{'#'*80}")
        print(f"Task: {task}")
        print(f"Quality Threshold: {quality_threshold}/10")
        print(f"Max Iterations: {self.max_iterations}")
        print(f"{'#'*80}\n")

        # Initial generation
        current_response = self.generate(task)
        self.history = []

        for iteration in range(self.max_iterations):
            print(f"\n{'='*60}")
            print(f"ITERATION {iteration + 1}")
            print(f"{'='*60}\n")

            print("Generated Response:")
            print("-" * 60)
            print(current_response)
            print("-" * 60)

            # Reflect on current response
            critique = self.reflect(task, current_response)

            print(f"\nQuality Score: {critique['quality_score']}/10")
            print(f"\nStrengths: {critique['strengths'][:200]}...")
            print(f"\nWeaknesses: {critique['weaknesses'][:200]}...")
            print(f"\nSuggestions: {critique['suggestions'][:200]}...")

            # Store iteration history
            self.history.append({
                "iteration": iteration + 1,
                "response": current_response,
                "critique": critique,
                "quality_score": critique['quality_score']
            })

            # Check if quality threshold is met
            if critique['quality_score'] >= quality_threshold:
                print(f"\n✓ Quality threshold met ({critique['quality_score']}/10)!")
                break

            # Improve response if not last iteration
            if iteration < self.max_iterations - 1:
                print(f"\nImproving response (Score: {critique['quality_score']}/10 < {quality_threshold}/10)...")
                current_response = self.improve(task, current_response, critique)
            else:
                print(f"\nMax iterations reached.")

        # Final summary
        print(f"\n{'#'*80}")
        print("FINAL SUMMARY")
        print(f"{'#'*80}")
        print(f"Total Iterations: {len(self.history)}")
        print(f"Initial Quality Score: {self.history[0]['quality_score']}/10")
        print(f"Final Quality Score: {self.history[-1]['quality_score']}/10")
        print(f"Improvement: +{self.history[-1]['quality_score'] - self.history[0]['quality_score']} points")

        print(f"\n{'='*60}")
        print("FINAL RESPONSE:")
        print(f"{'='*60}")
        print(current_response)
        print(f"{'='*60}\n")

        return {
            "task": task,
            "final_response": current_response,
            "iterations": len(self.history),
            "history": self.history,
            "initial_score": self.history[0]['quality_score'],
            "final_score": self.history[-1]['quality_score']
        }


if __name__ == "__main__":
    # Example usage
    print("=" * 80)
    print("Self-Reflection Pattern Example")
    print("=" * 80)

    # Create agent
    agent = SelfReflectionAgent(max_iterations=3)

    # Example tasks
    tasks = [
        "Write a brief explanation of what machine learning is for a beginner",
        "Create a short marketing email for a new fitness app",
        "Explain the concept of recursion in programming"
    ]

    for task in tasks:
        print(f"\n\n{'*'*80}")
        print(f"NEW TASK")
        print(f"{'*'*80}")

        try:
            result = agent.run(task, quality_threshold=8)

            # Print iteration progress
            print("\nIteration Progress:")
            for item in result['history']:
                print(f"  Iteration {item['iteration']}: Score {item['quality_score']}/10")

        except Exception as e:
            print(f"Error: {str(e)}")
            print("Note: Make sure to set OPENAI_API_KEY environment variable")
            break
