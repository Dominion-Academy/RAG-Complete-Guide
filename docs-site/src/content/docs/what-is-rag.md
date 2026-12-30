---
title: What is RAG? Retrieval-Augmented Generation explained
description: Learn what Retrieval-Augmented Generation is, why LLMs need external knowledge, and how the RAG pipeline works step by step.
---

Retrieval-Augmented Generation (RAG) is a pattern for answering questions with a language model using documents the model was not trained on. Instead of relying only on what the model memorized during training, the system first finds relevant fragments in an external source and then passes them to the model together with the question.

A language model can write plausible text about almost anything, but it does not know your private notes, fresh documentation, or today's news. When it lacks facts, it may invent an answer. RAG reduces that risk: the answer is built from fragments that exist in the source.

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

The same idea works with other sources: a graph database, SQL tables, or web search results. Those variants are covered later in this guide.

## Key terms

- **Chunk**: a piece of a document kept small enough to fit into a prompt and precise enough to be useful.
- **Embedding**: a vector of numbers representing the meaning of a text.
- **Vector database**: a storage that can quickly find vectors close to a query vector.
- **Retriever**: the component that turns a query into a list of relevant chunks.
- **Context**: the text passed to the model in the prompt.

## Where to go next

Set up the environment and run your first example in [Quickstart](../quickstart/). Then inspect a minimal n-gram retriever in [First RAG with n-grams](../first-rag/).

All code lives in the [RAG Complete Guide repository](https://github.com/Dominion-Academy/RAG-Complete-Guide).
