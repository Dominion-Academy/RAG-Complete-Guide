---
title: "Iterative RAG: refining queries until the context is enough"
description: "Follow Iterative RAG as it retrieves documents, checks whether the context is sufficient, writes a next query and accumulates evidence up to three iterations."
---

Some questions need facts scattered across several documents. A single retrieval pass may find only part of them. Iterative RAG keeps searching: after each retrieval it checks whether the collected context is enough and, if not, asks the model for the next query. Unlike an agent, the LLM here has two narrow jobs: judge sufficiency and write the next search query.

```mermaid
flowchart LR
  Q["Question"] --> R["Retrieve with current query"]
  R --> A["Accumulate unique documents"]
  A --> C{"Context sufficient?"}
  C -- "yes, limit or no new facts" --> G["Generate final answer"]
  C -- "no" --> N["LLM writes next query"]
  N --> R
```

## How the loop works

`IterativeRAG` in `src/meta_architectures/iterative_rag.py` runs up to `max_iterations=3` iterations with `top_k=5` and `max_chars=8000`:

1. Retrieve documents for the current query.
2. Add new documents to the accumulated context, skipping duplicates by document id.
3. Ask the LLM for a JSON object with `sufficient` (boolean) and `next_query` (short search query or `null`).
4. Stop if the context is sufficient, there is no `next_query`, the query has already been tried, no new documents were found or the iteration limit is reached. Otherwise continue with the new query.

Each `IterationStep` stores the query, the documents and the `sufficient` verdict. On the last allowed iteration, or when a search returns no new documents, the code stops before calling the sufficiency check, so that step keeps `sufficient=None`. If the sufficiency response is invalid JSON or lacks a boolean, the code treats it as sufficient and stops: a safe fallback that avoids an endless loop. The final answer is generated from the original question and all accumulated documents, not from the last sub-query alone.

Every extra round adds a retrieval, a sufficiency check and possibly a generation; the final answer is one more LLM call. Increasing `max_iterations` raises the latency and cost ceiling.

## Run the demo

```bash
uv run python -m src.modules.meta_architectures.iterative_rag
```

The demo asks a question with two facts in different documents: "Какой отдел придумал протокол про эмодзи и какая вакансия требует знания структуры хайку 5-7-5?". It prints one line per round with `Раунд`, the query, the number of documents, their source files and the `достаточно` value, then the final answer. In a typical run round 1 finds the emoji protocol but not the vacancy (`достаточно=False`), writes a narrower query about the haiku structure and round 2 finds `jobs.md` (`достаточно=True`). It needs Qdrant (`docker compose up -d qdrant`), the embedding model on first run and LLM credentials in `.env`.

## Source files

- [iterative_rag.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/meta_architectures/iterative_rag.py)
- [src/meta_architectures/iterative_rag.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/meta_architectures/iterative_rag.py)
- [common.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/meta_architectures/common.py)

## Where to go next

See how a model can choose tools for a task in [Agentic RAG](../agentic-rag/).
