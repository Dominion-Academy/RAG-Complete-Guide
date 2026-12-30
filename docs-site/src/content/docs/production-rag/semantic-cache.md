---
title: "Semantic caching for RAG: RedisVL, thresholds and TTL"
description: "Cache RAG answers by meaning with RedisVL SemanticCache: cosine distance thresholds, TTL, tenant isolation, fail-open behavior and degraded answers."
---

A semantic cache stores answers and looks up a new question by meaning instead of exact text. Users repeat and paraphrase questions, and every avoided LLM call saves money and seconds of latency. A plain string cache misses paraphrases; a semantic cache embeds the question, compares it with cached question vectors by cosine distance and returns the saved answer if the distance is below the threshold. Otherwise the RAG pipeline runs and stores the answer with a TTL.

```mermaid
flowchart LR
  Q["Question"] --> E["Embedding"]
  E --> C{"Semantic cache lookup"}
  C -- "hit" --> A["Saved answer"]
  C -- "miss or cache error" --> P["RAG pipeline"]
  P --> S["Store answer with TTL"]
  S --> R["Answer"]
```

## How the cache works

- Redis Stack keeps the cache in memory; the RedisVL `SemanticCache` creates a vector index and stores the prompt, response, metadata and a prompt vector. FastEmbed uses the same embedding model as the knowledge store, so questions and documents share one vector space.
- The cache uses an exact `FLAT` index rather than approximate HNSW, so the distance next to the threshold is not distorted by approximate search. The metric is cosine distance: lower means closer, with values from 0 to 2.
- On a hit, the answer keeps its documents in metadata, adds `cache_lookup="hit"`, the distance and saved token counts, and returns zero LLM tokens. On a miss the pipeline runs, generates an answer and stores it with `cache_lookup="miss"`. A Redis error during lookup or store is logged; `cache_lookup` becomes `error` or `store_error` and the answer still reaches the user. The cache is fail-open, not a new point of failure.

## Threshold and TTL

A strict threshold misses paraphrases, a loose threshold returns an answer to a different question. Distances depend on the embedding model, language and domain, so the threshold is tuned on labeled paraphrase and non-paraphrase pairs. In a course example the distance `0.2666` between two different questions about the same company caused a false hit at threshold `0.3`, while paraphrases at `0.1590` and `0.2765` were missed at `0.1`. When positive and negative pairs overlap, one threshold is not enough: change the embedding model or the caching rules.

TTL defaults to a sliding window: RedisVL refreshes it on every hit, so a frequently asked question can live indefinitely. Invalidation is needed after documents, prompts or the embedding model change. Changing the embedding model requires a new cache index name or deleting the old index, because the stored vector dimension changes.

## Isolation, degraded answers and errors

- Cache entries are isolated by a `tenant` filter taken from the authenticated session, not from the user's text. If answers depend on department or permissions, those fields must also be part of the cache key or filter; otherwise one department can receive an answer for another.
- Degraded answers from a failed LLM or fallback are not stored, so a temporary outage does not become a cached answer.
- Monitor memory, `maxmemory` and eviction policy. With `noeviction` Redis rejects writes and the pipeline logs `store_error`; with `allkeys-lru` old entries are evicted for a dedicated cache instance. A cache is not the source of truth and can be lost on restart.
- Check hits on labeled paraphrase pairs and keep an eye on false positives after changing the threshold, embedding model or prompt.

## Where to go next

Read about [Dialog RAG](../chat/), [Monitoring](../monitoring/) of cache hits and misses, or return to the [Production RAG overview](../).
