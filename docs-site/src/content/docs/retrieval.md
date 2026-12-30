---
title: "RAG retrieval: BM25, hybrid search and SPLADE"
description: "Compare lexical BM25, sparse SPLADE and hybrid dense plus sparse retrieval, and run Qdrant examples for each method."
---

Retrieval finds documents relevant to a query. Lexical methods match words, semantic methods compare meaning, and hybrid methods combine both. This section shows each option with runnable examples.

## Lexical and sparse retrieval

**BM25** ranks documents by term frequency and inverse document frequency. It needs no neural network and works well for exact names, terms and rare words. The in-memory example uses `rank_bm25.BM25Okapi` with a small list of five paper abstracts, lowercases words, applies a Porter stemmer and asks for the query "BERT transformer understanding":

```bash
uv run python -m src.modules.vector_search.retrieval.bm25_in_memory
```

The script prints a score for every document and the top two texts. The top result is the survey about transformer models; the second result is a reminder that lexical scores are not perfect.

**BM25 in Qdrant** uses `FastEmbedSparseEmbeddingsModel` to store sparse BM25 vectors in a Qdrant collection `sparse_documents` and queries the top three chunks. It needs the prepared dataset (`falcon_refined_web/data.csv`) and a running Qdrant service.

**SPLADE** is a learned sparse representation: it predicts weights for words, including related terms that do not appear in the text. The example uses `prithivida/Splade_PP_en_v1`, stores vectors in `splade_documents` and queries the top three results.

**Hybrid search** stores both a dense FastEmbed vector and a sparse BM25 vector in the `hybrid_documents` collection, queries both spaces and prints the combined matches from both searches (the current implementation does not remove duplicates). The full pipeline goes further: `hybrid_rag_full_pipeline.py` splits texts recursively, uses SPLADE and dense embeddings, and calls `QdrantHybridRAG.generate()` to produce an answer with an LLM.

Run the examples from the repository root:

```bash
uv run python -m src.modules.vector_search.retrieval.bm25_in_memory
uv run python -m src.modules.vector_search.retrieval.bm25_in_qdrant
uv run python -m src.modules.vector_search.retrieval.splade_in_qdrant
uv run python -m src.modules.vector_search.retrieval.hybrid_search
uv run python -m src.modules.vector_search.retrieval.hybrid_rag_full_pipeline
```

The Qdrant examples need `uv run python -m src.datasets.falcon_refined_web.load_dataset` and `docker compose up -d qdrant`. The full hybrid pipeline also needs `LLM_BASE_URL`, `LLM_MODEL` and `LLM_API_KEY` in `.env` and prints `Answer:` with token counts. The first run downloads FastEmbed and SPLADE models.

## Source files

- [bm25_in_memory.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/vector_search/retrieval/bm25_in_memory.py)
- [bm25_in_qdrant.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/vector_search/retrieval/bm25_in_qdrant.py)
- [splade_in_qdrant.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/vector_search/retrieval/splade_in_qdrant.py)
- [hybrid_search.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/vector_search/retrieval/hybrid_search.py)
- [hybrid_rag_full_pipeline.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/vector_search/retrieval/hybrid_rag_full_pipeline.py)
- [src/architectures/hybrid_rag.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/architectures/hybrid_rag.py)
- [src/components/embeddings.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/components/embeddings.py)

## Where to go next

After retrieval returns candidates, a reranker can reorder them by relevance. Read about [reranking and Fusion RAG](../reranking/).
