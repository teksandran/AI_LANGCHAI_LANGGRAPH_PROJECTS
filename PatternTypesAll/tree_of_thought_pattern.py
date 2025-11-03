"""
Tree-of-Thought Pattern
Explores multiple reasoning paths simultaneously and evaluates them.
"""

from typing import List, Dict, Any, Tuple
from langchain_openai import ChatOpenAI
from langchain.prompts import PromptTemplate
from langchain.chains import LLMChain
import os

class TreeNode:
    """Represents a node in the thought tree"""

    def __init__(self, thought: str, parent=None, depth: int = 0):
        self.thought = thought
        self.parent = parent
        self.children = []
        self.depth = depth
        self.score = 0.0
        self.evaluation = ""

    def add_child(self, child_node):
        """Add a child node"""
        self.children.append(child_node)

    def get_path(self) -> List[str]:
        """Get the path from root to this node"""
        path = []
        current = self
        while current:
            path.insert(0, current.thought)
            current = current.parent
        return path


class TreeOfThoughtAgent:
    """Agent that uses Tree-of-Thought reasoning"""

    def __init__(self, api_key: str = None, max_depth: int = 3, branches_per_node: int = 3):
        self.llm = ChatOpenAI(
            temperature=0.8,
            model="gpt-3.5-turbo",
            api_key=api_key or os.getenv("OPENAI_API_KEY")
        )
        self.max_depth = max_depth
        self.branches_per_node = branches_per_node
        self.tree_nodes = []

    def generate_thoughts(self, problem: str, current_path: List[str]) -> List[str]:
        """Generate multiple possible next thoughts"""
        context = "\n".join([f"Step {i+1}: {thought}" for i, thought in enumerate(current_path)])

        generation_prompt = PromptTemplate(
            input_variables=["problem", "context", "num_thoughts"],
            template="""You are solving the following problem step by step:

Problem: {problem}

Current reasoning path:
{context}

Generate {num_thoughts} different possible next steps or thoughts to continue solving this problem.
Each thought should explore a different approach or angle.

Format your response as a numbered list:
1. [First thought]
2. [Second thought]
3. [Third thought]

Thoughts:"""
        )

        chain = LLMChain(llm=self.llm, prompt=generation_prompt)
        context_str = context if context else "Starting fresh..."

        result = chain.run(
            problem=problem,
            context=context_str,
            num_thoughts=self.branches_per_node
        )

        # Parse thoughts
        thoughts = self._parse_thoughts(result)
        return thoughts

    def _parse_thoughts(self, text: str) -> List[str]:
        """Parse numbered thoughts from text"""
        thoughts = []
        lines = text.strip().split('\n')

        for line in lines:
            line = line.strip()
            # Match patterns like "1.", "1)", "1:", etc.
            if line and (line[0].isdigit() or line.startswith('-')):
                # Remove numbering
                thought = line
                for prefix in ['1.', '2.', '3.', '4.', '5.', '6.', '7.', '8.', '9.', '0.', '-', '*']:
                    if thought.startswith(prefix):
                        thought = thought[len(prefix):].strip()
                        break
                if thought:
                    thoughts.append(thought)

        return thoughts[:self.branches_per_node]

    def evaluate_thought(self, problem: str, path: List[str]) -> Tuple[float, str]:
        """Evaluate how promising a thought path is"""
        path_str = "\n".join([f"Step {i+1}: {thought}" for i, thought in enumerate(path)])

        evaluation_prompt = PromptTemplate(
            input_variables=["problem", "path"],
            template="""Evaluate the following reasoning path for solving a problem.

Problem: {problem}

Reasoning Path:
{path}

Evaluate this path on:
1. Correctness: Is the reasoning logically sound?
2. Progress: Does it move toward solving the problem?
3. Completeness: Is it close to a final solution?
4. Clarity: Is the reasoning clear and well-structured?

Provide:
1. A score from 0.0 to 1.0 (where 1.0 is excellent)
2. A brief explanation of the score

Format:
SCORE: [0.0-1.0]
REASONING: [Your explanation]

Evaluation:"""
        )

        chain = LLMChain(llm=self.llm, prompt=evaluation_prompt)
        result = chain.run(problem=problem, path=path_str)

        # Parse evaluation
        score, reasoning = self._parse_evaluation(result)
        return score, reasoning

    def _parse_evaluation(self, text: str) -> Tuple[float, str]:
        """Parse score and reasoning from evaluation"""
        score = 0.5  # Default score
        reasoning = text

        lines = text.split('\n')
        for i, line in enumerate(lines):
            if line.strip().upper().startswith('SCORE:'):
                try:
                    score_text = line.split(':', 1)[1].strip()
                    score = float(score_text)
                except:
                    pass
            elif line.strip().upper().startswith('REASONING:'):
                reasoning = line.split(':', 1)[1].strip()
                # Get rest of lines as reasoning
                if i + 1 < len(lines):
                    reasoning += ' ' + ' '.join(lines[i+1:])
                break

        return score, reasoning

    def build_tree(self, problem: str) -> TreeNode:
        """Build the tree of thoughts"""
        # Create root node
        root = TreeNode(thought=f"Problem: {problem}", depth=0)
        self.tree_nodes = [root]

        # Queue for BFS traversal
        queue = [root]

        print(f"\n{'='*60}")
        print("BUILDING TREE OF THOUGHTS")
        print(f"{'='*60}\n")

        while queue:
            current_node = queue.pop(0)

            # Stop at max depth
            if current_node.depth >= self.max_depth:
                continue

            print(f"\nDepth {current_node.depth} - Expanding node:")
            print(f"  {current_node.thought[:100]}...")

            # Get path to current node
            path = current_node.get_path()[1:]  # Exclude root problem statement

            # Generate next thoughts
            thoughts = self.generate_thoughts(problem, path)

            print(f"  Generated {len(thoughts)} branches")

            # Create child nodes
            for thought in thoughts:
                child_node = TreeNode(
                    thought=thought,
                    parent=current_node,
                    depth=current_node.depth + 1
                )
                current_node.add_child(child_node)
                self.tree_nodes.append(child_node)
                queue.append(child_node)

        return root

    def evaluate_tree(self, problem: str, root: TreeNode):
        """Evaluate all leaf nodes in the tree"""
        print(f"\n{'='*60}")
        print("EVALUATING PATHS")
        print(f"{'='*60}\n")

        leaf_nodes = [node for node in self.tree_nodes if not node.children]

        for i, node in enumerate(leaf_nodes, 1):
            path = node.get_path()[1:]  # Exclude root
            print(f"\nEvaluating Path {i}/{len(leaf_nodes)} (Depth: {node.depth}):")

            score, reasoning = self.evaluate_thought(problem, path)
            node.score = score
            node.evaluation = reasoning

            print(f"  Score: {score:.2f}")
            print(f"  Reasoning: {reasoning[:150]}...")

    def get_best_path(self) -> Tuple[TreeNode, List[str], float]:
        """Get the highest-scoring path"""
        leaf_nodes = [node for node in self.tree_nodes if not node.children]
        best_node = max(leaf_nodes, key=lambda n: n.score)
        best_path = best_node.get_path()[1:]  # Exclude root
        return best_node, best_path, best_node.score

    def run(self, problem: str) -> Dict[str, Any]:
        """Run the Tree-of-Thought process"""
        print(f"\n{'#'*80}")
        print("TREE-OF-THOUGHT AGENT")
        print(f"{'#'*80}")
        print(f"Problem: {problem}")
        print(f"Max Depth: {self.max_depth}")
        print(f"Branches per Node: {self.branches_per_node}")
        print(f"{'#'*80}\n")

        # Build tree
        root = self.build_tree(problem)

        # Evaluate all paths
        self.evaluate_tree(problem, root)

        # Get best path
        best_node, best_path, best_score = self.get_best_path()

        # Print results
        print(f"\n{'#'*80}")
        print("RESULTS")
        print(f"{'#'*80}")
        print(f"Total nodes explored: {len(self.tree_nodes)}")
        print(f"Best path score: {best_score:.2f}")
        print(f"\nBest reasoning path:")
        for i, step in enumerate(best_path, 1):
            print(f"  {i}. {step}")

        print(f"\nEvaluation: {best_node.evaluation}")
        print(f"{'#'*80}\n")

        return {
            "problem": problem,
            "best_path": best_path,
            "best_score": best_score,
            "total_nodes": len(self.tree_nodes),
            "evaluation": best_node.evaluation
        }


if __name__ == "__main__":
    # Example usage
    print("=" * 80)
    print("Tree-of-Thought Pattern Example")
    print("=" * 80)

    # Create agent
    agent = TreeOfThoughtAgent(max_depth=2, branches_per_node=3)

    # Example problems
    problems = [
        "How can a small business improve its online presence?",
        "What are the key steps to learn a new programming language effectively?",
        "How should someone prepare for a career change?"
    ]

    for problem in problems:
        print(f"\n\n{'*'*80}")
        print(f"NEW PROBLEM")
        print(f"{'*'*80}")

        try:
            result = agent.run(problem)
        except Exception as e:
            print(f"Error: {str(e)}")
            print("Note: Make sure to set OPENAI_API_KEY environment variable")
            break
