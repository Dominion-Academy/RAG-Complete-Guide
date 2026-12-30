---
title: "Metadata extraction and filtering in RAG with Qdrant"
description: "Learn why payload filters matter in RAG, how to extract metadata filters from a query with an LLM and how to apply payload and full-text filters in Qdrant."
---

Metadata adds structure to chunks: department, access level, rating, category, date. Semantic similarity alone cannot tell a 2026 policy from a 2018 one, an official HR document from a chat message or a guide for Moscow from a guide for Astana. Filtering by payload narrows the search before comparing vectors and keeps answers within the right part of the knowledge base.

## Two examples

**Extracting filters from a query.** `metadata_extraction.py` defines `LLMMetadataExtractor`. The LLM receives a description of allowed fields: `department` with values `research`, `engineering`, `marketing`, and `rating` from 0 to 5 with `min_rating`/`max_rating` keys. It returns a small JSON object with filters mentioned in the query, no invented filters and `{}` when nothing was mentioned. For example, "Мне нужны хорошие статьи из R&D" becomes `{"department": "research", "min_rating": 4}`. The script turns the JSON into a Qdrant `Filter` with `FieldCondition`s and runs three Russian queries, printing the extracted JSON and the resulting filter object. Asking the model for domain fields first and mapping them to Qdrant conditions separately keeps the prompt short and the mapping testable. This script does not connect to Qdrant.

**Filtering points in Qdrant.** `metadata_filtering.py` loads the sample points from `data.py`, embeds their texts with FastEmbed, creates the collection `qdrant_filtering_documents` on `localhost:6333` and queries it with two filters: a simple `must` filter for `access_level == "public"` and `department == "research"`, then a combined filter. It then shows `client.scroll` with a filter and pagination using the returned offset.

```python
from qdrant_client.models import FieldCondition, Filter, MatchValue

query_filter = Filter(
    must=[FieldCondition(key="access_level", match=MatchValue(value="public"))],
    should=[
        FieldCondition(key="department", match=MatchValue(value="research")),
        FieldCondition(key="department", match=MatchValue(value="marketing")),
    ],
    must_not=[
        FieldCondition(key="category", match=MatchValue(value="медицина")),
    ],
)
```

Qdrant filter clauses work like boolean logic: `must` is AND, `should` is OR, `must_not` excludes matches. Conditions include exact `MatchValue`, `MatchAny`, `MatchExcept`, numeric `Range`, `DatetimeRange` and `IsEmptyCondition`. Filters are applied before the HNSW graph search, so the vector search only walks points that pass the filter.

## Indexes, full-text search and scrolling

- **Payload indexes** make filters fast: Qdrant builds an inverted index from value to point ids. Index a field only when you filter on it often, because every index uses memory; fields with high cardinality and strong selectivity help most. Create indexes before loading data, with `keyword`, `integer`, `float`, `bool` or `datetime` schema depending on the field.
- **Full-text index** is a payload index with a tokenizer, lowercase normalization, a stemmer and optional stopwords. After creating it, `MatchTextAny` finds points containing any of the words and `MatchPhrase` searches a phrase; both require the text index, and phrase matching needs `phrase_matching=True`.
- **Scroll** returns points that match a filter without vector search, in pages. Each call returns records and an `offset` for the next page; when there are no more records, `offset` is `None`.

## Run the examples

```bash
uv run python -m src.modules.vector_search.extra.metadata_extraction
docker compose up -d qdrant
uv run python -m src.modules.vector_search.extra.metadata_filtering
```

`metadata_extraction.py` needs `LLM_BASE_URL`, `LLM_MODEL` and `LLM_API_KEY` in `.env`; it does not connect to Qdrant. `metadata_filtering.py` needs a running Qdrant and the FastEmbed model, which is downloaded on first run; no LLM key is required. Its output prints the applied filter conditions, matching points with scores, and two pages of scroll results.

## Source files

- [metadata_extraction.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/vector_search/extra/metadata_extraction.py)
- [metadata_filtering.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/vector_search/extra/metadata_filtering.py)
- [data.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/vector_search/extra/data.py)
- [src/components/utils.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/components/utils.py)

## Where to go next

See all the pieces together in the [canonical RAG pipeline](../canonical-rag/), then learn how to measure the result in [RAG evaluation](../evaluation/).
