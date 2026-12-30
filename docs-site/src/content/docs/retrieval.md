---
title: "RAG retrieval methods: BM25, hybrid search and SPLADE"
description: "Compare lexical BM25, sparse SPLADE and hybrid dense plus sparse retrieval, understand sparse vectors and run Qdrant examples for each method."
---

Retrieval finds documents relevant to a query. Lexical methods match words, semantic methods compare meaning, and hybrid methods combine both. Dense vectors are good at meaning but can drift to a related topic and miss exact names, codes or rare terms; BM25 handles those terms but fails on synonyms. This section shows each option with runnable examples.

## Lexical retrieval with BM25

**BM25** ranks documents by term frequency, inverse document frequency and document length. It is an evolution of TF-IDF: repeated occurrences stop adding score after a point, and long documents are penalized so a random long text does not win by size alone.

```text
score(D, Q) = Σ IDF(qi) * TF(qi, D) * (k1 + 1) / (TF(qi, D) + k1 * (1 - b + b * |D| / avgdl))
```

`TF` is the number of occurrences of the term in the document, `IDF` is how rare the term is in the collection, `avgdl` is the average document length. `k1` (usually 1.2–2.0) controls term saturation and `b` (usually 0.75) controls length normalization. BM25 needs no neural network and works well for exact names, terms and rare words.

The in-memory example uses `rank_bm25.BM25Okapi` with five paper abstracts, lowercases words, applies a Porter stemmer and asks for the query "BERT transformer understanding":

```bash
uv run python -m src.modules.vector_search.retrieval.bm25_in_memory
```

The script prints a score for every document and the top two texts. In a run only the survey about transformer models gets a non-zero score (`1.17283047`); the second result is an unrelated federated-learning abstract, a reminder that lexical scores are not perfect.

## Sparse and dense vectors

Dense vectors come from neural networks. Their length is fixed by the model (often 768 or 1024 dimensions) and each coordinate has no meaning on its own; the vector works as a whole. Sparse vectors are built from text: each coordinate corresponds to a word or token hash, and only coordinates with non-zero weight are stored. There is one vector entry per token, so the dimension can easily reach tens of thousands. Qdrant stores sparse vectors as two arrays, indices and values.

Sparse vector support differs between databases: FAISS and sqlite-vec do not support sparse vectors, PostgreSQL pgvector offers the `sparsevec` type, and Qdrant, Chroma and Milvus support sparse search.

Named vectors let one point hold several vectors under different names. In `hybrid_search.py` the collection has a `dense` vector and a `bm2_sparse` vector, and the same point stores both:

```python
dense_response = client.query_points(
    collection_name="hybrid_documents",
    query=query_dense_embedding,
    using="dense",
    limit=3,
)
```

**BM25 in Qdrant** uses `FastEmbedSparseEmbeddingsModel` to store sparse BM25 vectors in a Qdrant collection `sparse_documents` and queries the top three chunks. FastEmbed computes term frequencies, while Qdrant applies IDF through `Modifier.IDF`.

**SPLADE** is a learned sparse representation. Its vector length matches a BERT tokenizer vocabulary, and weights are predicted for tokens that appear in the text and for related tokens that do not. Negative values are clipped to zero and positive values are passed through `log(1 + x)`, which leaves a sparse vector with term expansion. The example uses the English model `prithivida/Splade_PP_en_v1`, stores vectors in `splade_documents` and queries the top three results. SPLADE is heavier than BM25 and in FastEmbed is available for English.

## Hybrid search and the full pipeline

**Hybrid search** stores both a dense FastEmbed vector and a sparse BM25 vector in the `hybrid_documents` collection, queries both spaces and prints the combined matches from both searches. The current implementation does not remove duplicates: `unique_doc_ids` is built from the inserted `points` list rather than from the two result lists, so every retrieved point passes the check.

```mermaid
flowchart LR
  Q["Query"] --> D["Dense search"]
  Q --> S["Sparse search"]
  D --> M["Merge results"]
  S --> M
  M --> C["Top-k context"]
  C --> L["LLM"]
  L --> A["Answer"]
```

The full pipeline goes further: `hybrid_rag_full_pipeline.py` takes the first 100 dataset texts, splits them recursively (`max_chars=1024`, `overlap=256`), uses SPLADE and dense embeddings in the collection `hybrid_documents_full`, and calls `QdrantHybridRAG.generate()` to retrieve five dense and five sparse documents, deduplicate them and produce an answer with an LLM.

Run the examples from the repository root:

```bash
uv run python -m src.modules.vector_search.retrieval.bm25_in_memory
uv run python -m src.modules.vector_search.retrieval.bm25_in_qdrant
uv run python -m src.modules.vector_search.retrieval.splade_in_qdrant
uv run python -m src.modules.vector_search.retrieval.hybrid_search
uv run python -m src.modules.vector_search.retrieval.hybrid_rag_full_pipeline
```

The Qdrant examples need `uv run python -m src.datasets.falcon_refined_web.load_dataset` and `docker compose up -d qdrant`. The full hybrid pipeline also needs `LLM_BASE_URL`, `LLM_MODEL` and `LLM_API_KEY` in `.env` and prints `Answer:` with token counts. The first run downloads FastEmbed and SPLADE models.

## Advanced retrieval patterns

These four patterns are not separate runnable scripts in the repository. They are ways to use metadata and multiple representations when a single small chunk is either too noisy for search or too short for generation:

- **Parent Document Retriever** indexes small child chunks with a `parent_id`; after search the parent chunk or document is passed to the LLM. Retrieval stays precise while generation gets full context, at the cost of extra noise and storage.
- **Sentence Window Retrieval** indexes single sentences and stores the `n` sentences before and after each sentence. After retrieval the windows are merged without duplicates. It fits continuous prose but is weaker for tables and code.
- **Hierarchical Retrieval** stores a tree `document -> section -> paragraph -> sentence` with ids at each level. If most top-k chunks belong to one parent, they are replaced by that parent. It solves fragmented answers but requires an explicit hierarchy.
- **Multi-Vector Retrieval** indexes several representations of one chunk, such as a summary, a hypothetical question and the chunk itself, all pointing to the original text. It improves recall for question-shaped queries and costs LLM calls during indexing plus synchronization when documents change.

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
