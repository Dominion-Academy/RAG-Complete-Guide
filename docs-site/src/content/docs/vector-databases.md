---
title: "Vector databases for RAG: FAISS, Qdrant, pgvector and more"
description: "Compare vector databases used in the guide, including FAISS, sqlite-vec, pgvector, Qdrant, Chroma and Milvus, and run each example with Docker."
---

A vector database stores embeddings together with the original text and payload, and finds the vectors nearest to a query vector. For a few thousand vectors a brute-force scan is fast enough; for millions, databases build an approximate index. **HNSW** is one such graph index: it trades a small amount of recall for much faster search.

## When to choose a database

- **FAISS and sqlite-vec** run inside your process without a server. FAISS suits local experiments with flat or HNSW indexes; sqlite-vec fits when data already lives in SQLite and vectors should sit next to relational rows.
- **pgvector** is the natural choice when PostgreSQL is already your main database and you want SQL queries, transactions and vector search in one place.
- **Qdrant** is a standalone vector database with payload filtering and support for dense, sparse and hybrid search; this guide uses it for the hybrid and Fusion RAG pipelines.
- **Chroma** offers a simple collection API for quick prototypes and works in memory or as a server.
- **Milvus** targets larger collections and cluster deployments, while Milvus Lite is convenient for local experiments.

## Prepare the dataset

All examples in this section load the same 1000 documents:

```bash
uv run python -m src.datasets.falcon_refined_web.load_dataset
```

The script downloads the `neural-bridge/rag-dataset-12000` dataset from Hugging Face and writes `src/datasets/falcon_refined_web/data.csv`. If Hugging Face asks for authentication, put `HF_TOKEN` in `.env`. The scripts read the query "What is the Berry Export Summary 2028 and what is its purpose?" and print the top five matches with scores and the first 100 characters of each document.

## Databases in the repository

| Database | Example files | What it needs |
|---|---|---|
| FAISS | `faiss_example.py` (flat index), `faiss_hnsw_example.py` (HNSW) | Runs in process, no server |
| SQLite + sqlite-vec | `sqlite_vec_example.py` | In-memory SQLite with the `sqlite_vec` extension, no server |
| PostgreSQL + pgvector | `pgvector_example.py`, `pgvector_hnsw_example.py` | `docker compose up -d postgres`, connection settings from `.env` (host `localhost`, port `5433`) |
| Qdrant | `qdrant_example.py` (in-memory), `qdrant_hnsw_example.py` (server) | `docker compose up -d qdrant`, server on `localhost:6333` |
| Chroma | `chroma_example.py` (in-memory), `chroma_advanced_example.py` (HTTP client) | `docker compose up -d chromadb`, server on `localhost:8000` |
| Milvus | `milvus_example.py` (Milvus Lite, `./milvus.db`), `milvus_hnsw_example.py` (server) | `docker compose up -d milvus` for the server example, `localhost:19530`; Attu UI is on port 3000 if started |

Run any example from the repository root:

```bash
uv run python -m src.modules.vector_search.vector_databases.faiss_example
uv run python -m src.modules.vector_search.vector_databases.qdrant_example
uv run python -m src.modules.vector_search.vector_databases.pgvector_example
```

Replace the module name with any file from the table. Server-backed examples fail with a connection error until the matching Docker service is running. The first run also downloads the FastEmbed model used to build embeddings.

## Source files

- [faiss_example.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/vector_search/vector_databases/faiss_example.py)
- [faiss_hnsw_example.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/vector_search/vector_databases/faiss_hnsw_example.py)
- [sqlite_vec_example.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/vector_search/vector_databases/sqlite_vec_example.py)
- [pgvector_example.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/vector_search/vector_databases/pgvector_example.py)
- [pgvector_hnsw_example.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/vector_search/vector_databases/pgvector_hnsw_example.py)
- [qdrant_example.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/vector_search/vector_databases/qdrant_example.py)
- [qdrant_hnsw_example.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/vector_search/vector_databases/qdrant_hnsw_example.py)
- [chroma_example.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/vector_search/vector_databases/chroma_example.py)
- [chroma_advanced_example.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/vector_search/vector_databases/chroma_advanced_example.py)
- [milvus_example.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/vector_search/vector_databases/milvus_example.py)
- [milvus_hnsw_example.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/vector_search/vector_databases/milvus_hnsw_example.py)
- [src/components/knowledge_storage.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/components/knowledge_storage.py)
- [src/datasets/falcon_refined_web/load_dataset.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/datasets/falcon_refined_web/load_dataset.py)

## Where to go next

The quality of retrieval also depends on how text is cut before embedding. The next topic covers [text splitting and chunking](../text-splitting/).
