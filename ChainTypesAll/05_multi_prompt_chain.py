"""
5. MultiPromptChain - Extension of RouterChain with multiple prompt templates
"""

from langchain.chains.router import MultiPromptChain
from langchain.chains import LLMChain
from langchain.chains.router.llm_router import LLMRouterChain, RouterOutputParser
from langchain.chains.router.multi_prompt_prompt import MULTI_PROMPT_ROUTER_TEMPLATE
from langchain.prompts import PromptTemplate
from langchain_openai import ChatOpenAI
from dotenv import load_dotenv

load_dotenv()

def run_multi_prompt_chain():
    """MultiPromptChain example with multiple specialized prompts"""

    llm = ChatOpenAI(temperature=0.7, model="gpt-3.5-turbo")

    # Define different prompt templates for different topics
    prompt_infos = [
        {
            "name": "code_review",
            "description": "Good for reviewing code and providing feedback",
            "prompt_template": """You are an expert code reviewer. Review the following code
            and provide constructive feedback:

            {input}

            Your review:"""
        },
        {
            "name": "documentation",
            "description": "Good for writing documentation",
            "prompt_template": """You are a technical writer. Write clear documentation for:

            {input}

            Documentation:"""
        },
        {
            "name": "debugging",
            "description": "Good for debugging code and finding errors",
            "prompt_template": """You are a debugging expert. Analyze this code/error and suggest fixes:

            {input}

            Debug analysis:"""
        },
        {
            "name": "optimization",
            "description": "Good for optimizing code performance",
            "prompt_template": """You are a performance optimization expert. Suggest optimizations for:

            {input}

            Optimization suggestions:"""
        }
    ]

    # Create destination chains
    destination_chains = {}
    for p_info in prompt_infos:
        name = p_info["name"]
        prompt_template = p_info["prompt_template"]
        prompt = PromptTemplate(template=prompt_template, input_variables=["input"])
        chain = LLMChain(llm=llm, prompt=prompt)
        destination_chains[name] = chain

    # Create default chain
    default_prompt = PromptTemplate(
        template="Answer the question: {input}",
        input_variables=["input"]
    )
    default_chain = LLMChain(llm=llm, prompt=default_prompt)

    # Create router
    destinations = [f"{p['name']}: {p['description']}" for p in prompt_infos]
    destinations_str = "\n".join(destinations)
    router_template = MULTI_PROMPT_ROUTER_TEMPLATE.format(destinations=destinations_str)
    router_prompt = PromptTemplate(
        template=router_template,
        input_variables=["input"],
        output_parser=RouterOutputParser(),
    )
    router_chain = LLMRouterChain.from_llm(llm, router_prompt)

    # Create MultiPromptChain
    chain = MultiPromptChain(
        router_chain=router_chain,
        destination_chains=destination_chains,
        default_chain=default_chain,
        verbose=True
    )

    print("=== MultiPromptChain Example ===")

    # Test with different inputs
    inputs = [
        "Review this function: def add(a, b): return a + b",
        "Write docs for a REST API endpoint that creates users",
        "Why am I getting a NullPointerException in my Java code?",
        "How can I make this loop faster? for i in range(1000000): print(i)"
    ]

    for inp in inputs:
        print(f"\n{'='*60}")
        print(f"Input: {inp}")
        result = chain.run(inp)
        print(f"Output: {result}")

if __name__ == "__main__":
    run_multi_prompt_chain()
