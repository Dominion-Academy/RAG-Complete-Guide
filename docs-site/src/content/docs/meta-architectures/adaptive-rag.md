---
title: "Adaptive RAG: choosing a strategy per query"
description: "Learn how Adaptive RAG routes each question to direct answering or vector search, and run the router demo on two questions."
---

Not every question needs retrieval. Adaptive RAG adds a router in front of the pipeline: a small LLM call classifies the question and chooses a route before answering.

## Routes

`QueryRouter` in `src/meta_architectures/adaptive_rag.py` chooses between two routes: `no_retrieval` and `vector_search`. It returns a JSON object with `route` and `reason`. If the response cannot be parsed or the route is unknown, the router falls back to `vector_search`.

- `no_retrieval`: the model answers directly without searching documents. This is enough for simple questions like "Сколько будет 2 + 2?".
- `vector_search`: `AdaptiveRAG` retrieves documents from the helpdesk collection, builds a context limited by `max_chars` and answers using only that context.

## Run the demo

```bash
uv run python -m src.modules.meta_architectures.adaptive_rag
```

The demo asks the router two questions and prints `Маршрут`, `Причина`, number of documents and the answer for each. For a simple arithmetic question you should see `no_retrieval` with zero documents; for a question about AI HelpDesk you should see `vector_search` with retrieved documents. The demo needs Qdrant (`docker compose up -d qdrant`) and LLM credentials in `.env`; the first run also loads the embedding model.

## Source files

- [adaptive_rag.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/meta_architectures/adaptive_rag.py)
- [src/meta_architectures/adaptive_rag.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/meta_architectures/adaptive_rag.py)
- [common.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/meta_architectures/common.py)

## Where to go next

Read about [Corrective RAG](../corrective-rag/) to see what happens when retrieval returns bad documents.
