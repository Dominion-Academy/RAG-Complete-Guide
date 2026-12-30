---
title: "Reranking and Fusion RAG for better retrieval"
description: "Learn how rerankers reorder retrieved chunks, what Fusion RAG adds, and run the Fusion RAG pipeline with Qdrant."
---

Retrieval is built for speed: it compares hundreds or thousands of candidates and returns a short list. A reranker looks at the query and each candidate together and scores their relevance more carefully. It is slower per document, so it only touches the small list returned by retrieval.

## Two ideas in the repository

- **Cross-encoder reranker.** `FastEmbedReranker` in `src/components/rerankers.py` wraps `TextCrossEncoder` with the model `Xenova/ms-marco-MiniLM-L-6-v2`. It takes documents from one or more result lists, removes duplicates, scores each document against the query and returns the top `k`.
- **Reciprocal Rank Fusion.** `RRFReranker` combines several ranked lists without a neural model: each document gets the sum of `1 / (rank + k)` with `k = 60` over the lists where it appears. Documents that are high in several lists rise to the top.
- **Fusion RAG.** `QdrantFusionRAG` in `src/architectures/fusion_rag.py` builds both dense FastEmbed and sparse SPLADE vectors, runs two Qdrant prefetch queries and merges them with `FusionQuery(fusion=Fusion.DBSF)`. The demo `fusion_rag_full_pipeline.py` splits 100 dataset texts recursively (`max_chars=1024`, `overlap=256`), stores them in `fusion_documents_full` and asks the LLM to answer using the retrieved context.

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
