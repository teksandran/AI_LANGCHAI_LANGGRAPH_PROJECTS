# LangChain - Complete List of Chain Types (24)

A comprehensive collection of all 24 LangChain chain types with working examples and detailed documentation.

## Overview

This project contains working implementations of all major LangChain chain types, organized into categories for easy learning and reference.

## Prerequisites

- Python 3.8 or higher
- OpenAI API key

## Installation

1. Clone or download this repository

2. Install required packages:
```bash
pip install -r requirements.txt
```

3. Create a `.env` file in the project root:
```bash
cp .env.example .env
```

4. Add your OpenAI API key to the `.env` file:
```
OPENAI_API_KEY=your_api_key_here
```

## Chain Types

### Basic Chains

#### 1. LLMChain
The most fundamental chain that calls an LLM with a prompt.
- **Use Case**: Simple question-answering, text generation
- **File**: [01_llm_chain.py](01_llm_chain.py)
- **Example**: Generate company names from product descriptions

#### 2. SimpleSequentialChain
Chains where the output of one step becomes the input to the next.
- **Use Case**: Multi-step transformations with single input/output
- **File**: [02_simple_sequential_chain.py](02_simple_sequential_chain.py)
- **Example**: Generate company name → Generate slogan

#### 3. SequentialChain
Advanced sequential chain supporting multiple inputs/outputs at each step.
- **Use Case**: Complex multi-step workflows with multiple variables
- **File**: [03_sequential_chain.py](03_sequential_chain.py)
- **Example**: Generate play synopsis and review from title and era

### Router Chains

#### 4. RouterChain
Routes inputs to specialized sub-chains based on content.
- **Use Case**: Dynamic routing to domain-specific chains
- **File**: [04_router_chain.py](04_router_chain.py)
- **Example**: Route questions to physics/math/history experts

#### 5. MultiPromptChain
Extension of RouterChain with multiple specialized prompt templates.
- **Use Case**: Content-aware routing to different processing pipelines
- **File**: [05_multi_prompt_chain.py](05_multi_prompt_chain.py)
- **Example**: Route to code review, documentation, debugging, or optimization

### Document Chains

#### 6. RetrievalQAChain
Question answering over documents using retrieval.
- **Use Case**: RAG (Retrieval-Augmented Generation) applications
- **File**: [06_retrieval_qa_chain.py](06_retrieval_qa_chain.py)
- **Example**: Answer questions about LangChain documentation

#### 7. ConversationalRetrievalChain
QA with conversation history and memory.
- **Use Case**: Chatbots with document context
- **File**: [07_conversational_retrieval_chain.py](07_conversational_retrieval_chain.py)
- **Example**: Interactive Q&A about Python programming

#### 8. AnalyzeDocumentChain
Analyze a single long document.
- **Use Case**: Document summarization and question answering
- **File**: [08_analyze_document_chain.py](08_analyze_document_chain.py)
- **Example**: Summarize and answer questions about AI article

### Document Processing Chains

#### 9. MapReduceDocumentsChain
Process documents in parallel then combine results.
- **Use Case**: Large-scale document processing
- **File**: [09_map_reduce_documents_chain.py](09_map_reduce_documents_chain.py)
- **Example**: Summarize quarterly sales reports

#### 10. StuffDocumentsChain
Stuff all documents into a single prompt.
- **Use Case**: Small document sets that fit in context
- **File**: [10_stuff_documents_chain.py](10_stuff_documents_chain.py)
- **Example**: Summarize machine learning concepts

#### 11. RefineDocumentsChain
Iteratively refine output by processing documents sequentially.
- **Use Case**: High-quality summaries through iterative refinement
- **File**: [11_refine_documents_chain.py](11_refine_documents_chain.py)
- **Example**: Build comprehensive climate change summary

#### 12. RetrievalChain
Generic retrieval-based chain using LCEL (LangChain Expression Language).
- **Use Case**: Modern retrieval patterns with LCEL
- **File**: [12_retrieval_chain.py](12_retrieval_chain.py)
- **Example**: Answer quantum computing questions

### Specialized Chains

#### 13. SummarizationChain
Specialized chain for document summarization.
- **Use Case**: Document summarization with various strategies
- **File**: [13_summarization_chain.py](13_summarization_chain.py)
- **Example**: Summarize AI history with different methods

#### 14. ConversationalChain
Chat with memory and conversation history.
- **Use Case**: Chatbots and conversational AI
- **File**: [14_conversational_chain.py](14_conversational_chain.py)
- **Example**: Interactive chat with buffer and summary memory

#### 15. APIChain
Make API calls based on natural language queries.
- **Use Case**: Natural language to API interactions
- **File**: [15_api_chain.py](15_api_chain.py)
- **Example**: Query weather APIs using natural language

#### 16. SQLDatabaseChain
Query SQL databases using natural language.
- **Use Case**: Text-to-SQL, database querying
- **File**: [16_sql_database_chain.py](16_sql_database_chain.py)
- **Example**: Query product database with natural language

### Advanced Chains

#### 17. PALChain (Program-Aided Language)
Solves problems by generating and executing code.
- **Use Case**: Complex reasoning and mathematical problems
- **File**: [17_pal_chain.py](17_pal_chain.py)
- **Example**: Solve word problems by generating Python code

#### 18. LLMMathChain
Solve mathematical problems using LLM and Python REPL.
- **Use Case**: Mathematical calculations and problem-solving
- **File**: [18_llm_math_chain.py](18_llm_math_chain.py)
- **Example**: Calculate complex mathematical expressions

#### 19. HyDE Chain (Hypothetical Document Embedder)
Generate hypothetical documents for better retrieval.
- **Use Case**: Improved semantic search and retrieval
- **File**: [19_hyde_chain.py](19_hyde_chain.py)
- **Example**: Enhanced document retrieval using hypothetical answers

#### 20. ConstitutionalChain
Self-critique and revision based on constitutional principles.
- **Use Case**: Ethical AI, content moderation, output refinement
- **File**: [20_constitutional_chain.py](20_constitutional_chain.py)
- **Example**: Ensure responses follow ethical guidelines

### Utility Chains

#### 21. TransformChain
Transform input data before passing to next chain.
- **Use Case**: Data preprocessing and transformation
- **File**: [21_transform_chain.py](21_transform_chain.py)
- **Example**: Clean text, extract data, calculate statistics

#### 22. EmbeddingChain
Custom chain for working with embeddings.
- **Use Case**: Semantic similarity, custom retrieval logic
- **File**: [22_embedding_chain.py](22_embedding_chain.py)
- **Example**: Semantic similarity search and custom retrieval

#### 23. ValidationChain / GuardrailChain
Validate and filter LLM outputs.
- **Use Case**: Output validation, content filtering, format checking
- **File**: [23_validation_chain.py](23_validation_chain.py)
- **Example**: Validate length, format, safety, and JSON structure

#### 24. MultiInputChain
Handle multiple inputs and combine them intelligently.
- **Use Case**: Complex workflows with multiple data sources
- **File**: [24_multi_input_chain.py](24_multi_input_chain.py)
- **Example**: Combine user data, preferences, and history for recommendations

## Usage

### Run Individual Chain Examples

Each chain has its own Python file that can be run independently:

```bash
python 01_llm_chain.py
python 02_simple_sequential_chain.py
# ... and so on
```

### Run Interactive Menu

Use the main menu to explore all chains interactively:

```bash
python main.py
```

This will present an interactive menu where you can:
- Run individual chain examples (1-24)
- Run all chains sequentially (option 0)
- Quit (option q)

## Project Structure

```
ChainTypesAll/
├── README.md                                  # This file
├── requirements.txt                           # Python dependencies
├── .env.example                              # Environment variables template
├── main.py                                   # Interactive menu runner
├── 01_llm_chain.py                          # LLMChain example
├── 02_simple_sequential_chain.py            # SimpleSequentialChain example
├── 03_sequential_chain.py                   # SequentialChain example
├── 04_router_chain.py                       # RouterChain example
├── 05_multi_prompt_chain.py                 # MultiPromptChain example
├── 06_retrieval_qa_chain.py                 # RetrievalQAChain example
├── 07_conversational_retrieval_chain.py     # ConversationalRetrievalChain example
├── 08_analyze_document_chain.py             # AnalyzeDocumentChain example
├── 09_map_reduce_documents_chain.py         # MapReduceDocumentsChain example
├── 10_stuff_documents_chain.py              # StuffDocumentsChain example
├── 11_refine_documents_chain.py             # RefineDocumentsChain example
├── 12_retrieval_chain.py                    # RetrievalChain example
├── 13_summarization_chain.py                # SummarizationChain example
├── 14_conversational_chain.py               # ConversationalChain example
├── 15_api_chain.py                          # APIChain example
├── 16_sql_database_chain.py                 # SQLDatabaseChain example
├── 17_pal_chain.py                          # PALChain example
├── 18_llm_math_chain.py                     # LLMMathChain example
├── 19_hyde_chain.py                         # HyDE Chain example
├── 20_constitutional_chain.py               # ConstitutionalChain example
├── 21_transform_chain.py                    # TransformChain example
├── 22_embedding_chain.py                    # EmbeddingChain example
├── 23_validation_chain.py                   # ValidationChain example
└── 24_multi_input_chain.py                  # MultiInputChain example
```

## Key Concepts

### Chain Categories

1. **Basic Chains**: Fundamental building blocks (LLMChain, Sequential chains)
2. **Router Chains**: Intelligent routing based on input content
3. **Document Chains**: Working with documents and retrieval
4. **Document Processing**: Different strategies for processing multiple documents
5. **Specialized Chains**: Domain-specific chains (API, SQL, Conversation)
6. **Advanced Chains**: Complex reasoning and generation patterns
7. **Utility Chains**: Helper chains for transformation and validation

### Common Patterns

- **Sequential Processing**: Chain outputs as inputs (Simple/Sequential/Transform)
- **Retrieval-Augmented Generation (RAG)**: Combine retrieval with generation
- **Memory Integration**: Maintain conversation history
- **Code Generation**: Use LLMs to write and execute code
- **Multi-Document Processing**: Map-Reduce, Stuff, Refine strategies
- **Validation and Safety**: Guardrails and output validation

## Best Practices

1. **Choose the Right Chain**: Match chain type to your use case
2. **Use Verbose Mode**: Set `verbose=True` during development to understand chain behavior
3. **Handle Errors**: Wrap chain calls in try-except blocks
4. **Manage Context**: Be aware of token limits, especially with document chains
5. **Test Incrementally**: Start with simple examples before complex chains
6. **Monitor Costs**: Track API usage, especially with multiple LLM calls

## Common Issues and Solutions

### Issue: "No module named 'dotenv'"
**Solution**: Install python-dotenv: `pip install python-dotenv`

### Issue: "OpenAI API key not found"
**Solution**: Ensure your `.env` file exists and contains `OPENAI_API_KEY=your_key`

### Issue: "Rate limit exceeded"
**Solution**: Add delays between requests or upgrade your OpenAI plan

### Issue: "Context length exceeded"
**Solution**: Use Map-Reduce or Refine chains instead of Stuff for large documents

## Learning Path

Recommended order for learning:

1. Start with **Basic Chains** (1-3): Understand fundamentals
2. Explore **Document Chains** (6-12): Learn retrieval patterns
3. Try **Specialized Chains** (13-16): See domain-specific applications
4. Experiment with **Advanced Chains** (17-20): Complex reasoning
5. Master **Utility Chains** (21-24): Data transformation and validation
6. Study **Router Chains** (4-5): Dynamic routing patterns

## Resources

- [LangChain Documentation](https://python.langchain.com/)
- [LangChain GitHub](https://github.com/langchain-ai/langchain)
- [OpenAI API Documentation](https://platform.openai.com/docs/)
- [LangChain Expression Language (LCEL)](https://python.langchain.com/docs/expression_language/)

## Contributing

Feel free to:
- Report issues
- Suggest improvements
- Add new examples
- Fix bugs

## License

This project is for educational purposes. Please refer to LangChain and OpenAI terms of service for usage restrictions.

## Acknowledgments

- Built with [LangChain](https://github.com/langchain-ai/langchain)
- Powered by [OpenAI](https://openai.com/)
- Examples inspired by LangChain documentation and community

## Version

- **Version**: 1.0.0
- **LangChain**: 0.1.0
- **Last Updated**: 2025

---

**Happy Chain Building! 🔗**
