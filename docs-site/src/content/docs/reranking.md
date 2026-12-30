---
title: "Reranking and Fusion RAG for better retrieval results"
description: "Learn how cross-encoder rerankers reorder retrieved chunks, how RRF and DBSF fusion work, and run the Fusion RAG pipeline with Qdrant."
---

Retrieval is built for speed: it compares hundreds or thousands of candidates and returns a short list. A reranker looks at the query and each candidate together and scores their relevance more carefully. It is slower per document, so it only touches the small list returned by retrieval.

## Bi-encoders and cross-encoders

An embedding model is a **bi-encoder**: it encodes the query and each document separately, so document vectors can be computed once and reused. A **cross-encoder** receives the query and one document together in a single model call and returns a relevance score. It sees the interaction between their tokens and ranks more accurately, but it cannot precompute document vectors and is much slower per pair.

`FastEmbedReranker` in `src/components/rerankers.py` wraps `TextCrossEncoder` with the model `Xenova/ms-marco-MiniLM-L-6-v2`. It takes documents from one or more result lists, removes duplicates, scores each document against the query and returns the top `k`.

## Combining ranked lists

When several retrievers return candidates, their scores live on different scales and cannot be added directly. Two simple algorithms combine the lists by rank or distribution:

- **Reciprocal Rank Fusion (RRF)** combines several ranked lists without a neural model. Each document gets the sum of `1 / (rank + k)` with `k = 60` over the lists where it appears; the code uses `rank + 1 + 60` for a zero-based index. Documents high in several lists rise to the top. RRF needs no score calibration and is tolerant of errors at the bottom of each list.
- **Distribution-Based Score Fusion (DBSF)** normalizes the scores of each list with mean `μ` and standard deviation `σ`: `(score - μ) / σ`, clamps the result to `[-3, 3]` to limit outliers, then sums the normalized scores per document. Unlike RRF, DBSF uses how far a score is from the rest of its list. Qdrant implements both fusions natively inside `FusionQuery`.

The repository exposes `RRFReranker` for any list of `Document` objects. `FastEmbedReranker` has the same `rerank(query, *document_groups, top_k=...)` interface and downloads its cross-encoder model on first use:

```python
from src.components.rerankers import FastEmbedReranker, RRFReranker

# dense_documents and sparse_documents come from two retrievers
reranked = FastEmbedReranker().rerank(query, dense_documents, sparse_documents, top_k=5)
fused = RRFReranker(k=60).rerank(query, dense_documents, sparse_documents, top_k=5)
```

## Fusion RAG

`QdrantFusionRAG` in `src/architectures/fusion_rag.py` builds both dense FastEmbed and sparse SPLADE vectors, runs two Qdrant prefetch queries (`limit=top_k` each) and merges them with `FusionQuery(fusion=Fusion.DBSF)`. The demo `fusion_rag_full_pipeline.py` takes the first 100 dataset texts, splits them recursively (`max_chars=1024`, `overlap=256`), stores them in `fusion_documents_full` and asks the LLM to answer using the top three merged chunks.

```mermaid
flowchart LR
  Q["Query"] --> D["Dense vector"]
  Q --> S["SPLADE sparse vector"]
  D --> P1["Qdrant dense prefetch"]
  S --> P2["Qdrant sparse prefetch"]
  P1 --> F["DBSF fusion"]
  P2 --> F
  F --> T["Top-k chunks"]
  T --> L["LLM"]
  L --> A["Answer"]
```

## Run the Fusion RAG demo

Prepare the dataset, start Qdrant and configure `.env`:

```bash
uv run python -m src.datasets.falcon_refined_web.load_dataset
docker compose up -d qdrant
uv run python -m src.modules.vector_search.post_retrieval.fusion_rag_full_pipeline
```

The demo needs `LLM_BASE_URL`, `LLM_MODEL` and `LLM_API_KEY` in `.env`. It prints `Answer:` followed by the model response and input/output token counts. The first run also downloads the dense and SPLADE models. `FastEmbedReranker` and `RRFReranker` are components for your own pipelines; the repository demo imports the Fusion RAG architecture directly.

## Source files

- [fusion_rag_full_pipeline.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/vector_search/post_retrieval/fusion_rag_full_pipeline.py)
- [src/architectures/fusion_rag.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/architectures/fusion_rag.py)
- [src/components/rerankers.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/components/rerankers.py)
- [src/components/knowledge_storage.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/components/knowledge_storage.py)

## Where to go next

Another way to narrow retrieval is filtering by structured fields. Read about [metadata extraction and filtering](../metadata/).
