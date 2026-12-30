---
title: "Vector databases for RAG: FAISS, Qdrant, pgvector and more"
description: "Compare vector databases used in the guide, including FAISS, sqlite-vec, pgvector, Qdrant, Chroma and Milvus, and run each example with Docker."
---

A vector database stores embeddings together with the original text and payload fields, and finds the vectors nearest to a query vector. It adds persistence, updates, metadata filters and an approximate index on top of the embedding model.

## How nearest-neighbor search works

With `N` vectors of dimension `d`, a brute-force scan computes a similarity for every vector: `O(N*d)` operations per query. That is fast for a few thousand vectors and too slow for millions. Approximate nearest-neighbor (ANN) indexes trade a small amount of recall for speed:

- **IVF (inverted file index)** clusters vectors with k-means, stores a centroid per cluster and searches only the `p` closest clusters. The cost drops from `O(N*d)` to `O(k*d + p*(N/k)*d)`; a small `p` is faster but may miss neighbors.
- **HNSW** builds a multi-level graph. Search starts at the sparse top level and descends to the dense bottom level, visiting up to `M` neighbors per node while keeping `ef` candidates in memory. `M` and `ef` control the trade-off between recall, memory and query time.
- **Flat** indexes skip the graph and compare every vector. They give exact results and are the right default for small collections.

For unit-length vectors, L2 distance and cosine similarity rank vectors in the same order: `L2(A, B)^2 = 2 * (1 - cos(A, B))`. Normalizing vectors once lets a system use dot product or L2 without changing the ranking. FastEmbed returns normalized vectors, so the Qdrant examples use `Distance.DOT`.

## When to choose a database

- **FAISS and sqlite-vec** run inside your process without a server. FAISS suits local experiments with flat or HNSW indexes and GPU batches; sqlite-vec fits when data already lives in SQLite and vectors should sit next to relational rows.
- **pgvector** is the natural choice when PostgreSQL is already your main database and you want SQL queries, transactions and vector search in one place.
- **Qdrant** is a standalone vector database with payload filtering and support for dense, sparse and named vectors; this guide uses it for the hybrid and Fusion RAG pipelines.
- **Chroma** offers a simple collection API for quick prototypes and works in memory or as a server.
- **Milvus** targets larger collections and cluster deployments, while Milvus Lite is convenient for local experiments.

## Prepare the dataset

All examples in this section read the first 1000 texts from `falcon_refined_web/data.csv`:

```bash
uv run python -m src.datasets.falcon_refined_web.load_dataset
```

The script downloads the 12,000-document `neural-bridge/rag-dataset-12000` dataset from Hugging Face and writes `src/datasets/falcon_refined_web/data.csv`. If Hugging Face asks for authentication, put `HF_TOKEN` in `.env`. The scripts read the query "What is the Berry Export Summary 2028 and what is its purpose?" and print the top five matches with scores or distances and the first 100 characters of each document.

## Databases in the repository

| Database | Example files | What it needs |
|---|---|---|
| FAISS | `faiss_example.py` (flat index), `faiss_hnsw_example.py` (HNSW) | Runs in process, no server |
| SQLite + sqlite-vec | `sqlite_vec_example.py` | In-memory SQLite with the `sqlite_vec` extension, no server |
| PostgreSQL + pgvector | `pgvector_example.py`, `pgvector_hnsw_example.py` | `docker compose up -d postgres`, connection settings from `.env` (host `localhost`, port `5433`) |
| Qdrant | `qdrant_example.py` (in-memory), `qdrant_hnsw_example.py` (server) | `docker compose up -d qdrant`, server on `localhost:6333` |
| Chroma | `chroma_example.py` (in-memory), `chroma_advanced_example.py` (HTTP client) | `docker compose up -d chromadb`, server on `localhost:8000` |
| Milvus | `milvus_example.py` (Milvus Lite, `./milvus.db`), `milvus_hnsw_example.py` (server) | `docker compose up -d milvus` for the server example, `localhost:19530`; Attu UI is on port 3000 if started |

What differs between them in practice:

- **FAISS** is a library, not a database: it has no metadata fields, REST API or transactions, and the application maps vector ids to rows itself. If `k` is larger than the number of indexed vectors, FAISS returns `-1` for empty slots.
- **sqlite-vec** stores vectors in a virtual SQLite table and supports only exact scan; metadata filtering is ordinary SQL with JOINs. It fits local, desktop and mobile apps with up to a few hundred thousand vectors.
- **pgvector** adds `vector` and `halfvec` columns to PostgreSQL with IVFFlat and HNSW indexes. A `vector` column holds up to 2000 dimensions, `halfvec` up to 4000; HNSW needs RAM, and there is no GPU search, but transactions and SQL joins come for free.
- **Qdrant** can run in memory for notebooks or as a server with a dashboard at `localhost:6333/dashboard`. Filters run before the vector search, sparse and dense vectors can live in one collection, and deletes are soft until the optimizer removes points. Vector search runs on CPU.
- **Chroma** has a small collection API and HNSW indexes, and supports metadata and document filters. Limits include 4096 dimensions, a 16 KB document and a 128-byte id; it suits prototypes more than million-vector production collections.
- **Milvus** separates storage and compute and supports FLAT, IVF, HNSW, DiskANN and GPU indexes. The client must call `load_collection` before searching a server collection, and the server deployment is heavier than the other options.

```python
from qdrant_client import QdrantClient

local_client = QdrantClient(":memory:")
server_client = QdrantClient(url="http://localhost:6333")
```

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
