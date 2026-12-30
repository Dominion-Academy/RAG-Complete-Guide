---
title: "Adaptive RAG: routing queries to search or direct answers"
description: "Learn how Adaptive RAG routes each question to direct answering or vector search, how the router falls back safely, and run the demo on two questions."
---

Not every question needs retrieval. Adaptive RAG adds a router before generation: an LLM call classifies the question and chooses a strategy. A question like "2 + 2" can be answered directly without searching documents, while a question about company history should go through retrieval.

```mermaid
flowchart LR
  Q["Question"] --> R{"QueryRouter"}
  R -- "no_retrieval" --> D["LLM answers directly"]
  R -- "vector_search" --> S["Retrieve top-k chunks"]
  S --> G["LLM answers from context"]
  D --> A["Answer"]
  G --> A
```

## Routes and router

`QueryRouter` in `src/meta_architectures/adaptive_rag.py` chooses between two routes: `no_retrieval` and `vector_search`. It returns JSON with fields `route` and `reason`:

```json
{"route": "vector_search", "reason": "The question needs the AI HelpDesk knowledge base."}
```

- `no_retrieval`: the model answers directly without documents. This fits greetings, small talk and general questions like "Сколько будет 2 + 2?".
- `vector_search`: `AdaptiveRAG` retrieves documents from the helpdesk collection, builds a context limited by `max_chars=8000` and answers using only that context. `top_k=5` and `max_chars=8000` are the defaults.

If the response cannot be parsed or the route is unknown, the router falls back to `vector_search` and writes a fallback reason. The choice is deliberate: an unnecessary search costs tokens and time, while answering a document question from model memory risks a wrong answer. The router is still an LLM and can make a mistake in either direction; test it on a labeled set of questions before relying on it. To add another route, extend `QueryRouter.ROUTES`, describe it in the routing prompt and handle it in `AdaptiveRAG`.

## Run the demo

```bash
uv run python -m src.modules.meta_architectures.adaptive_rag
```

The demo asks two questions and prints `Маршрут`, `Причина`, number of documents and the answer for each. For a simple arithmetic question you should see `no_retrieval` with zero documents; for "Кто основал компанию и в каком году?" you should see `vector_search` with retrieved documents. The demo needs Qdrant (`docker compose up -d qdrant`) and LLM credentials in `.env`; the first run also loads the embedding model.

## Source files

- [adaptive_rag.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/meta_architectures/adaptive_rag.py)
- [src/meta_architectures/adaptive_rag.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/meta_architectures/adaptive_rag.py)
- [common.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/meta_architectures/common.py)

## Where to go next

Read about [Corrective RAG](../corrective-rag/) to see what happens when retrieval returns bad documents.
