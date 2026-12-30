---
title: "Metadata extraction and filtering in RAG"
description: "Learn how to extract metadata filters from a user query with an LLM and how to apply payload filters in Qdrant."
---

Metadata adds structure to chunks: department, access level, rating, category. Filtering by payload narrows the search before comparing vectors and keeps answers within the right part of the knowledge base.

## Two examples

**Extracting filters from a query.** `metadata_extraction.py` defines `LLMMetadataExtractor`. The LLM receives a description of allowed fields: `department` with values `research`, `engineering`, `marketing`, and `rating` from 0 to 5. It returns a small JSON object with the filters mentioned in the query and no invented filters. The script turns the JSON into a Qdrant `Filter` with `FieldCondition`s and runs three Russian queries, printing the extracted JSON and the resulting filter object.

**Filtering points in Qdrant.** `metadata_filtering.py` loads the sample points from `data.py`, embeds their texts with FastEmbed, creates the collection `qdrant_filtering_documents` on `localhost:6333` and queries it with a combined filter: `access_level == "public"`, `department == "research"` or `"marketing"`, and a category that must not match. It then shows `client.scroll` with a filter and pagination using the returned offset.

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
