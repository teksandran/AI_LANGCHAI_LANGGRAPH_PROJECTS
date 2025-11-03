# LangChain Chains Cheat Sheet

Quick reference for all 24 chain types.

## Basic Chains

### 1. LLMChain
```python
from langchain.chains import LLMChain
from langchain.prompts import PromptTemplate
from langchain_openai import ChatOpenAI

llm = ChatOpenAI(temperature=0.7)
prompt = PromptTemplate(input_variables=["topic"], template="Write about {topic}")
chain = LLMChain(llm=llm, prompt=prompt)
result = chain.run("AI")
```

### 2. SimpleSequentialChain
```python
from langchain.chains import SimpleSequentialChain

chain = SimpleSequentialChain(chains=[chain1, chain2], verbose=True)
result = chain.run("input")
```

### 3. SequentialChain
```python
from langchain.chains import SequentialChain

chain = SequentialChain(
    chains=[chain1, chain2],
    input_variables=["var1", "var2"],
    output_variables=["out1", "out2"]
)
```

## Router Chains

### 4. RouterChain
```python
from langchain.chains.router import MultiPromptChain

chain = MultiPromptChain(
    router_chain=router_chain,
    destination_chains=destination_chains,
    default_chain=default_chain
)
```

### 5. MultiPromptChain
```python
prompt_infos = [
    {"name": "physics", "description": "...", "prompt_template": "..."},
    {"name": "math", "description": "...", "prompt_template": "..."}
]
# Similar to RouterChain
```

## Document Chains

### 6. RetrievalQAChain
```python
from langchain.chains import RetrievalQA

qa_chain = RetrievalQA.from_chain_type(
    llm=llm,
    chain_type="stuff",
    retriever=retriever
)
result = qa_chain({"query": "What is...?"})
```

### 7. ConversationalRetrievalChain
```python
from langchain.chains import ConversationalRetrievalChain
from langchain.memory import ConversationBufferMemory

memory = ConversationBufferMemory(memory_key="chat_history")
qa = ConversationalRetrievalChain.from_llm(llm, retriever=retriever, memory=memory)
```

### 8. AnalyzeDocumentChain
```python
from langchain.chains import AnalyzeDocumentChain

chain = AnalyzeDocumentChain(combine_docs_chain=summarize_chain)
result = chain.run(document)
```

## Document Processing Chains

### 9. MapReduceDocumentsChain
```python
from langchain.chains import MapReduceDocumentsChain

chain = MapReduceDocumentsChain(
    llm_chain=map_chain,
    reduce_documents_chain=reduce_chain
)
```

### 10. StuffDocumentsChain
```python
from langchain.chains.combine_documents.stuff import StuffDocumentsChain

chain = StuffDocumentsChain(
    llm_chain=llm_chain,
    document_variable_name="context"
)
```

### 11. RefineDocumentsChain
```python
from langchain.chains import RefineDocumentsChain

chain = RefineDocumentsChain(
    initial_llm_chain=initial_chain,
    refine_llm_chain=refine_chain
)
```

### 12. RetrievalChain (LCEL)
```python
from langchain_core.runnables import RunnablePassthrough

chain = (
    {"context": retriever | format_docs, "question": RunnablePassthrough()}
    | prompt
    | llm
    | StrOutputParser()
)
```

## Specialized Chains

### 13. SummarizationChain
```python
from langchain.chains.summarize import load_summarize_chain

# chain_type: "stuff", "map_reduce", "refine"
chain = load_summarize_chain(llm, chain_type="stuff")
result = chain.run(documents)
```

### 14. ConversationalChain
```python
from langchain.chains import ConversationChain
from langchain.memory import ConversationBufferMemory

memory = ConversationBufferMemory()
conversation = ConversationChain(llm=llm, memory=memory)
response = conversation.predict(input="Hello!")
```

### 15. APIChain
```python
from langchain.chains import APIChain

chain = APIChain.from_llm_and_api_docs(
    llm=llm,
    api_docs=api_docs,
    limit_to_domains=["https://api.example.com"]
)
```

### 16. SQLDatabaseChain
```python
from langchain.chains import SQLDatabaseChain
from langchain_community.utilities import SQLDatabase

db = SQLDatabase.from_uri("sqlite:///database.db")
chain = SQLDatabaseChain.from_llm(llm, db=db)
result = chain.run("How many users are there?")
```

## Advanced Chains

### 17. PALChain
```python
from langchain.chains import PALChain

chain = PALChain.from_math_prompt(llm, verbose=True)
result = chain.run("If x=5 and y=3, what is x+y?")
```

### 18. LLMMathChain
```python
from langchain.chains import LLMMathChain

chain = LLMMathChain.from_llm(llm, verbose=True)
result = chain.run("What is 13^4?")
```

### 19. HyDE Chain
```python
from langchain.chains import HypotheticalDocumentEmbedder

embeddings = HypotheticalDocumentEmbedder(
    llm_chain=llm_chain,
    base_embeddings=base_embeddings
)
```

### 20. ConstitutionalChain
```python
from langchain.chains import ConstitutionalChain
from langchain.chains.constitutional_ai.models import ConstitutionalPrinciple

principles = [
    ConstitutionalPrinciple(
        name="Ethical",
        critique_request="...",
        revision_request="..."
    )
]
chain = ConstitutionalChain.from_llm(llm, chain=qa_chain, constitutional_principles=principles)
```

## Utility Chains

### 21. TransformChain
```python
from langchain.chains import TransformChain

def transform_func(inputs: dict) -> dict:
    return {"output": inputs["input"].upper()}

chain = TransformChain(
    input_variables=["input"],
    output_variables=["output"],
    transform=transform_func
)
```

### 22. EmbeddingChain
```python
from langchain_openai import OpenAIEmbeddings

embeddings = OpenAIEmbeddings()
vector = embeddings.embed_query("text")
vectors = embeddings.embed_documents(["doc1", "doc2"])
```

### 23. ValidationChain
```python
def validate(inputs: dict) -> dict:
    text = inputs["text"]
    is_valid = len(text.split()) > 10
    return {"text": text, "is_valid": is_valid}

validation_chain = TransformChain(
    input_variables=["text"],
    output_variables=["text", "is_valid"],
    transform=validate
)
```

### 24. MultiInputChain
```python
from langchain.chains import SequentialChain

chain = SequentialChain(
    chains=[transform_chain, llm_chain],
    input_variables=["input1", "input2", "input3"],
    output_variables=["output1", "output2"]
)
```

## Common Parameters

### LLM Configuration
```python
from langchain_openai import ChatOpenAI

llm = ChatOpenAI(
    temperature=0.7,      # 0-1, creativity
    model="gpt-3.5-turbo", # or "gpt-4"
    max_tokens=1000       # response length
)
```

### Memory Types
```python
from langchain.memory import (
    ConversationBufferMemory,      # Store all messages
    ConversationSummaryMemory,     # Summarize old messages
    ConversationBufferWindowMemory # Keep last N messages
)
```

### Chain Types for Documents
- **stuff**: Put all docs in one prompt (fastest, limited by context)
- **map_reduce**: Summarize each doc, then combine (scalable)
- **refine**: Iteratively refine answer (highest quality)
- **map_rerank**: Score each doc, return best (best for search)

### Vector Stores
```python
from langchain_community.vectorstores import FAISS, Chroma
from langchain_openai import OpenAIEmbeddings

embeddings = OpenAIEmbeddings()
vectorstore = FAISS.from_documents(documents, embeddings)
retriever = vectorstore.as_retriever(search_kwargs={"k": 3})
```

## Quick Tips

1. **Always use verbose=True during development**
   ```python
   chain = LLMChain(llm=llm, prompt=prompt, verbose=True)
   ```

2. **Handle errors gracefully**
   ```python
   try:
       result = chain.run(input)
   except Exception as e:
       print(f"Error: {e}")
   ```

3. **Monitor token usage**
   ```python
   from langchain.callbacks import get_openai_callback

   with get_openai_callback() as cb:
       result = chain.run(input)
       print(f"Tokens used: {cb.total_tokens}")
   ```

4. **Use streaming for long responses**
   ```python
   for chunk in chain.stream(input):
       print(chunk, end="", flush=True)
   ```

5. **Cache results to save costs**
   ```python
   from langchain.cache import InMemoryCache
   from langchain.globals import set_llm_cache

   set_llm_cache(InMemoryCache())
   ```

## Decision Tree: Which Chain to Use?

```
Need to process documents?
├─ Yes
│  ├─ Single document? → AnalyzeDocumentChain
│  ├─ Q&A over docs? → RetrievalQAChain
│  ├─ Conversational Q&A? → ConversationalRetrievalChain
│  └─ Summarize multiple docs?
│     ├─ Small docs? → StuffDocumentsChain
│     ├─ Many docs? → MapReduceDocumentsChain
│     └─ High quality? → RefineDocumentsChain
└─ No
   ├─ Simple prompt? → LLMChain
   ├─ Multiple steps? → SequentialChain
   ├─ Different routes? → RouterChain
   ├─ Chatbot? → ConversationalChain
   ├─ Math problem? → LLMMathChain or PALChain
   ├─ API call? → APIChain
   ├─ Database query? → SQLDatabaseChain
   ├─ Need validation? → ValidationChain
   └─ Complex workflow? → Combine multiple chains
```

## Environment Setup

```bash
# Install
pip install langchain langchain-openai langchain-community

# .env file
OPENAI_API_KEY=sk-...

# Load in Python
from dotenv import load_dotenv
load_dotenv()
```

## Common Imports

```python
# Core
from langchain.chains import LLMChain, SequentialChain
from langchain.prompts import PromptTemplate
from langchain_openai import ChatOpenAI, OpenAIEmbeddings

# Memory
from langchain.memory import ConversationBufferMemory

# Documents
from langchain.docstore.document import Document
from langchain.text_splitter import CharacterTextSplitter

# Vector stores
from langchain_community.vectorstores import FAISS

# Output parsers
from langchain_core.output_parsers import StrOutputParser
```
