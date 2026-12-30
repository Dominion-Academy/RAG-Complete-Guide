---
title: "Canonical RAG pipeline in Python"
description: "Walk through the full RAG pipeline: load documents, split them into chunks, embed, store vectors in Qdrant, retrieve context and generate an answer."
---

This page connects the pieces into a full RAG pipeline. It loads texts from the dataset, splits them into chunks, embeds the chunks, stores them in Qdrant, retrieves the three closest chunks for a question and passes them to an LLM.

## How the pipeline works

```mermaid
flowchart LR
  D["Documents"] --> S["split_by_words"]
  S --> E["FastEmbed"]
  E --> Q["Qdrant collection"]
  U["Question"] --> R["SimpleRetriever"]
  Q --> R
  R --> P["Prompt context"]
  P --> L["LLM"]
  L --> A["Answer"]
```

1. `load.py` reads the first 100 texts from `falcon_refined_web/data.csv`, splits each text with `split_by_words` and turns the chunks into `Document` objects with `doc_id` and chunk number metadata.
2. `QdrantCollectionKnowledgeStorage` embeds the chunks with `FastEmbedEmbeddingsModel` and stores them in the collection `canonical_rag_documents`.
3. `run.py` connects to the same collection, retrieves `TOP_K = 3` chunks for the question "What is the Berry Export Summary 2028 and what is its purpose?" and builds the system and user prompts.
4. The model receives the question and the retrieved context and answers in English.

## Run the pipeline

Prepare the dataset and start Qdrant:

```bash
uv run python -m src.datasets.falcon_refined_web.load_dataset
docker compose up -d qdrant
```

Load the documents into Qdrant:

```bash
uv run python -m src.modules.vector_search.canonical_rag.load
```

The script prints `Готово` when all chunks are stored. Now run the query:

```bash
uv run python -m src.modules.vector_search.canonical_rag.run
```

The run needs `LLM_BASE_URL`, `LLM_MODEL` and `LLM_API_KEY` in `.env` and a running Qdrant on `localhost:6333`. It prints the retrieved chunks, then `Answer:` with the model response and token counts. The expected answer in the module readme is a short summary of the Berry Export Summary 2028; exact wording depends on the model.

## Source files

- [load.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/vector_search/canonical_rag/load.py)
- [run.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/vector_search/canonical_rag/run.py)
- [readme.md](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/vector_search/canonical_rag/readme.md)
- [src/components/knowledge_storage.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/components/knowledge_storage.py)
- [src/components/text_splitters.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/components/text_splitters.py)
- [src/components/embeddings.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/components/embeddings.py)
- [src/components/llm.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/components/llm.py)
- [src/components/prompts.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/components/prompts.py)

## Where to go next

The basic pipeline always retrieves the top chunks for the original query. A further improvement is [query rewriting and transformation](../pre-retrieval/) before retrieval.
