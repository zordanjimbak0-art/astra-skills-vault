---
name: langchain-rag-pipeline
description: LangChain RAG pipeline with LCEL, vector stores, conversational retrieval, agents
tags: [langchain, rag, llm, vector-store, agents, python, openai, embeddings]
tier: on-demand
version: 1.0.0
---

# LangChain RAG Pipeline — LCEL Guide

## Install
```bash
pip install langchain langchain-openai langchain-community chromadb pypdf faiss-cpu
```

## Basic RAG Chain
```python
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langchain_community.vectorstores import Chroma
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.document_loaders import PyPDFLoader
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnablePassthrough

docs = PyPDFLoader('document.pdf').load()
chunks = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200).split_documents(docs)

embeddings = OpenAIEmbeddings(model='text-embedding-3-small')
vectorstore = Chroma.from_documents(chunks, embeddings, persist_directory='./db')
retriever = vectorstore.as_retriever(search_kwargs={'k': 5})

prompt = ChatPromptTemplate.from_messages([
    ('system', 'Answer based on context.\n\nContext:\n{context}'),
    ('human', '{question}'),
])
llm = ChatOpenAI(model='gpt-4o-mini', temperature=0)

rag_chain = (
    {'context': retriever | (lambda docs: '\n\n'.join(d.page_content for d in docs)),
     'question': RunnablePassthrough()}
    | prompt | llm | StrOutputParser()
)
print(rag_chain.invoke('What is the main topic?'))
```

## Conversational RAG
```python
from langchain.chains import create_history_aware_retriever, create_retrieval_chain
from langchain.chains.combine_documents import create_stuff_documents_chain
from langchain_core.messages import HumanMessage, AIMessage

contextualize_prompt = ChatPromptTemplate.from_messages([
    ('system', 'Rephrase question to standalone given chat history.'),
    ('placeholder', '{chat_history}'),
    ('human', '{input}'),
])
history_retriever = create_history_aware_retriever(llm, retriever, contextualize_prompt)

qa_prompt = ChatPromptTemplate.from_messages([
    ('system', 'Answer using context.\n\n{context}'),
    ('placeholder', '{chat_history}'),
    ('human', '{input}'),
])
chain = create_retrieval_chain(history_retriever, create_stuff_documents_chain(llm, qa_prompt))

history = []
q = 'What is the summary?'
result = chain.invoke({'input': q, 'chat_history': history})
history += [HumanMessage(content=q), AIMessage(content=result['answer'])]
```

## Tips
- text-embedding-3-small for cost efficiency (1536 dims)
- Chunk overlap 10-20% prevents context loss at boundaries
- Hybrid search beats pure semantic for factual queries
- Reranking with CrossEncoderReranker improves precision