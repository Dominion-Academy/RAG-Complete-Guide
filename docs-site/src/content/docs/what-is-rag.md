---
title: What is RAG? Retrieval-Augmented Generation explained
description: Learn what Retrieval-Augmented Generation is, why LLMs need external knowledge, how the RAG pipeline works and where retrieval can fail.
---

Retrieval-Augmented Generation (RAG) answers questions with a language model using documents the model was not trained on. The system finds relevant fragments in an external source, puts them into the prompt as context and asks the model to answer from that context.

RAG is not limited to vector databases. The external source can be a vector index, a graph database, SQL tables, a search engine or a set of notes. The guide starts with a minimal n-gram retriever and then moves to embeddings, hybrid search, graphs, SQL and web search.

## Why LLMs need retrieval

A language model has three constraints that retrieval helps with:

- **Frozen knowledge.** Model weights contain what was in the training data. They do not know your private documents, a release from last week or a changed policy. Retraining the model for every update is expensive and slow.
- **Hallucinations.** A model can produce a confident statement that is not supported by facts. Passing the needed fragments in the prompt reduces the risk: the answer is built from sources that exist.
- **Limited context.** The context window is finite, and a long prompt costs more and can lose details in the middle (the "lost in the middle" effect). Retrieval selects a few relevant fragments instead of sending the whole corpus.

RAG does not remove hallucinations completely. If retrieval finds irrelevant fragments or misses the answer, the model still sees poor context. Retrieval also adds latency and a new failure point. Fine-tuning is another way to adapt a model to a domain, but it changes the weights and needs to be repeated when data changes; RAG updates the external source instead.

## How the pipeline works

```mermaid
flowchart LR
  Q["Question"] --> R["Retriever"]
  K["Vector database"] --> R
  R --> C["Top-k chunks"]
  C --> P["Context in prompt"]
  Q --> P
  P --> L["LLM"]
  L --> A["Answer"]
```

1. **Indexing.** Documents are split into chunks, and each chunk is turned into an embedding, a numeric vector that captures its meaning. The vectors are stored in a vector database.
2. **Retrieval.** The user's question is turned into a vector too. The system searches for chunks whose vectors are close to the question vector and returns the top matches.
3. **Generation.** The found chunks are inserted into the prompt as context. The model answers the question using this context.

## Key terms

- **Chunk**: a piece of a document kept small enough to fit into a prompt and precise enough to be useful.
- **Embedding**: a vector of numbers representing the meaning of a text.
- **Vector database**: a storage that can quickly find vectors close to a query vector.
- **Retriever**: the component that turns a query into a list of relevant chunks.
- **Top-k**: the number of best-matching chunks the retriever returns.
- **Context**: the text passed to the model in the prompt.

## Where to go next

Set up the environment and run your first example in [Quickstart](../quickstart/). Then inspect a minimal n-gram retriever in [First RAG with n-grams](../first-rag/).

All code lives in the [RAG Complete Guide repository](https://github.com/Dominion-Academy/RAG-Complete-Guide).
