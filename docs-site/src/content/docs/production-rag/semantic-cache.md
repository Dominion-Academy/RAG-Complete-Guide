---
title: "Semantic caching for RAG: Redis, thresholds and TTL"
description: "Cache RAG answers by meaning with Redis Stack: FT.CREATE and FT.SEARCH, FLAT cosine distance, thresholds, TTL, fail-open behavior and degraded answers."
---

A semantic cache stores answers and looks up a new question by meaning instead of exact text. Users repeat and paraphrase questions, and every avoided LLM call saves money and seconds of latency. A plain string cache misses paraphrases; a semantic cache embeds the question, compares it with cached question vectors by cosine distance and returns the saved answer if the distance is not above the threshold. Otherwise the RAG pipeline runs and stores the answer with a TTL.

```mermaid
flowchart LR
  Q["Question"] --> E["Embedding"]
  E --> C{"Semantic cache lookup"}
  C -- "hit" --> A["Saved answer"]
  C -- "miss or cache error" --> P["RAG pipeline"]
  P --> S["Store answer with TTL"]
  S --> R["Answer"]
```

## Redis Stack and the vector index

Redis keeps the cache in memory, shared by several service instances and with TTL built into the store. Redis Stack adds the `search` module: it indexes hashes and JSON documents and supports text, vector, tag and numeric queries, so the vector index, filters and metadata live in one place. Redis holds short-lived answers; Qdrant still stores the knowledge base and its embeddings.

`RedisSemanticCache` creates the index with `FT.CREATE`:

```text
FT.CREATE production_rag_cache ON HASH PREFIX 1 production_rag_cache:
  SCHEMA
    prompt_vector VECTOR FLAT 6
      TYPE FLOAT32 DIM 384 DISTANCE_METRIC COSINE
```

The prefix binds the index to keys named `<name>:...`. The schema has one vector field, `prompt_vector`. `FLAT` scans all vectors exactly, so the distance near the threshold is not distorted by approximate `HNSW` search; with a few hundred cached questions exact search is predictable. `DIM` must match the embedding model: the course model `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2` returns 384-dimensional vectors. The metric is cosine distance, `1 - cos(u, v)`, from 0 to 2, where lower means closer.

A lookup runs `FT.SEARCH` with a KNN query:

```text
FT.SEARCH production_rag_cache
  "*=>[KNN 1 @prompt_vector $vector AS distance]"
  PARAMS 2 vector <384 bytes>
  RETURN 3 response metadata distance
  DIALECT 2
```

Redis returns the nearest record even when it is far from the question, so the wrapper compares `distance` with the threshold itself.

## Cache operations

`RedisSemanticCache(redis_url, embeddings_model, name="production_rag_cache", distance_threshold=0.1, ttl_seconds=3600, refresh_ttl_on_hit=True)` checks the index with `FT.INFO` and creates it only when it does not exist. An existing index is not recreated, and its vector dimension must already match the model.

- `store(query, answer)` embeds the query, packs the vector as little-endian `FLOAT32` bytes and builds the deterministic key `<name>:<sha256(query)>`; the same question overwrites its entry. The hash stores `prompt`, `response`, `metadata` (JSON with documents and token counts) and `prompt_vector`. With `ttl_seconds=None` the key gets `PERSIST`; otherwise `EXPIRE` sets the lifetime.
- `lookup(query)` embeds the new question, runs `FT.SEARCH` KNN without filters and reads the key, `response`, `metadata` and `distance`. No records or a distance above the threshold is a miss. On a hit the wrapper returns `RAGAnswer` with `cache_hit=True`, keeps the documents, sets `cache_lookup="hit"`, `distance` and saved input and output tokens, and returns zero LLM tokens. With `refresh_ttl_on_hit=True` it calls `EXPIRE` again on the found key; with `False` the lifetime counts from the last write.
- `clear()` deletes keys with the prefix `<name>:` through `SCAN` and `DEL` and leaves the index in place.

## Wrapper and fail-open behavior

`CachedPipeline(inner, cache, tracer=None)` wraps `RAGPipeline` and handles three outcomes:

1. **Hit.** The wrapper returns a copy of the cached answer with `timings_ms={"cache.lookup": ...}`. The inner pipeline and the LLM are not called.
2. **Miss.** The inner pipeline runs. The answer metadata gets `cache_lookup="miss"` and the timings keep the lookup time. A normal answer is stored with `cache_lookup="miss"`; a degraded answer is returned and not stored.
3. **Redis error.** A failed lookup is logged; `cache_lookup` becomes `"error"` and `cache_error` stores the exception class, while the RAG pipeline still runs. A failed store sets `cache_lookup="store_error"` and `cache_error`, logs a warning and returns the answer. The cache is fail-open and does not become a new point of failure.

The cache spans `cache.lookup` and `cache.store` are recorded through the shared tracer when one is passed.

## Threshold and TTL

A strict threshold misses paraphrases, a loose threshold returns an answer to a different question. Distances depend on the embedding model, language and domain, so the threshold is tuned on labeled paraphrase and non-paraphrase pairs. In a course example the distance `0.2666` between two different questions about the same company caused a false hit at threshold `0.3`, while paraphrases at `0.1590` and `0.2765` were missed at `0.1`. When positive and negative pairs overlap, one threshold is not enough: change the embedding model, add caching rules or refuse to cache such topics.

TTL defaults to a sliding window: the wrapper refreshes it with `EXPIRE` on every hit, so a frequently asked question can live indefinitely. After documents, the prompt or the embedding model change, the cache needs invalidation. A new embedding model requires a new index name or deleting the old index, because the stored vector dimension and vector space change.

The course implementation keeps one index and does not filter entries by tenant or department. If answers depend on permissions or user groups, use a separate index or add a filter over a trusted session attribute; never build the filter from the question text.

## Degraded answers and errors

- Answers from a failed LLM or fallback carry `degraded=True` and are not stored, so a temporary outage does not become a cached answer.
- Monitor memory, `maxmemory` and the eviction policy. With `noeviction` Redis rejects writes and the wrapper logs `store_error`; with `allkeys-lru` old entries are evicted, which suits a dedicated cache instance. The cache is not the source of truth and can be lost on restart.
- Log `distance` from the hit metadata, track the hit share on labeled paraphrase pairs and check false positives after changing the threshold, embedding model or prompt.

## Where to go next

Read about [Dialog RAG](../chat/), [Monitoring](../monitoring/) of cache hits and misses, or return to the [Production RAG overview](../).
