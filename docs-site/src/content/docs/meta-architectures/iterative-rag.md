---
title: "Iterative RAG: refining query and answer"
description: "Follow Iterative RAG as it checks whether context is sufficient, generates a next query and retrieves more documents up to three iterations."
---

Some questions need facts scattered across several documents. A single retrieval pass may find only part of them. Iterative RAG keeps searching: after each retrieval it checks whether the collected context is enough and, if not, asks the model for the next query.

## How the loop works

`IterativeRAG` in `src/meta_architectures/iterative_rag.py` runs up to `max_iterations=3` iterations:

1. Retrieve documents for the current query.
2. Add new documents to the accumulated context, skipping duplicates.
3. Ask the LLM for a JSON object with `sufficient` (boolean) and `next_query` (string or `null`).
4. Stop if the context is sufficient, there is no `next_query`, or the query has already been tried. Otherwise continue with the new query.

Each `IterationStep` stores the query, documents and the `sufficient` verdict. The final answer is generated from the accumulated context.

## Run the demo

```bash
uv run python -m src.modules.meta_architectures.iterative_rag
```

The demo prints one line per iteration with the query, number of documents, their source files and the `sufficient` value, then prints the final answer. It needs Qdrant (`docker compose up -d qdrant`), the embedding model on first run and LLM credentials in `.env`.

## Source files

- [iterative_rag.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/meta_architectures/iterative_rag.py)
- [src/meta_architectures/iterative_rag.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/meta_architectures/iterative_rag.py)
- [common.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/meta_architectures/common.py)

## Where to go next

See how a model can choose tools for a task in [Agentic RAG](../agentic-rag/).
