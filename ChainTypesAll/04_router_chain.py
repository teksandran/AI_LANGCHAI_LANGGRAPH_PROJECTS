"""
4. RouterChain - Routes inputs to specialized sub-chains based on content
"""

from langchain.chains.router import MultiPromptChain
from langchain.chains import ConversationChain
from langchain.chains.router.llm_router import LLMRouterChain, RouterOutputParser
from langchain.chains.router.multi_prompt_prompt import MULTI_PROMPT_ROUTER_TEMPLATE
from langchain.prompts import PromptTemplate
from langchain_openai import ChatOpenAI
from dotenv import load_dotenv

load_dotenv()

def run_router_chain():
    """RouterChain example - routes to different prompts based on input"""

    llm = ChatOpenAI(temperature=0, model="gpt-3.5-turbo")

    # Define destination chains
    physics_template = """You are a physics professor. Answer the following question:
    {input}"""

    math_template = """You are a mathematics professor. Answer the following question:
    {input}"""

    history_template = """You are a history professor. Answer the following question:
    {input}"""

    prompt_infos = [
        {
            "name": "physics",
            "description": "Good for answering questions about physics",
            "prompt_template": physics_template
        },
        {
            "name": "math",
            "description": "Good for answering math questions",
            "prompt_template": math_template
        },
        {
            "name": "history",
            "description": "Good for answering questions about history",
            "prompt_template": history_template
        }
    ]

    # Create destination chains
    destination_chains = {}
    for p_info in prompt_infos:
        name = p_info["name"]
        prompt_template = p_info["prompt_template"]
        prompt = PromptTemplate(template=prompt_template, input_variables=["input"])
        chain = ConversationChain(llm=llm, prompt=prompt, verbose=True)
        destination_chains[name] = chain

    # Create default chain
    default_prompt = PromptTemplate(
        template="Answer the question: {input}",
        input_variables=["input"]
    )
    default_chain = ConversationChain(llm=llm, prompt=default_prompt)

    # Create router prompt
    destinations = [f"{p['name']}: {p['description']}" for p in prompt_infos]
    destinations_str = "\n".join(destinations)
    router_template = MULTI_PROMPT_ROUTER_TEMPLATE.format(destinations=destinations_str)
    router_prompt = PromptTemplate(
        template=router_template,
        input_variables=["input"],
        output_parser=RouterOutputParser(),
    )

    # Create router chain
    router_chain = LLMRouterChain.from_llm(llm, router_prompt)

    # Create MultiPromptChain
    chain = MultiPromptChain(
        router_chain=router_chain,
        destination_chains=destination_chains,
        default_chain=default_chain,
        verbose=True
    )

    # Test the router
    print("=== RouterChain Example ===")

    questions = [
        "What is Newton's second law?",
        "What is the integral of x^2?",
        "Who was the first president of the United States?"
    ]

    for question in questions:
        print(f"\nQuestion: {question}")
        result = chain.run(question)
        print(f"Answer: {result}\n")

if __name__ == "__main__":
    run_router_chain()
