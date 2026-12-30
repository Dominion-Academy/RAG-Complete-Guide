---
title: "Monitoring RAG: Prometheus metrics, dashboards and alerts"
description: "Monitor production RAG with Prometheus: RED and RAG metrics, p95 stage latency, low-cardinality labels, Grafana dashboards and alert rules."
---

Monitoring collects numbers about the service and compares them with expected values. It does not replace evaluation on a golden dataset or tracing of one request: metrics show aggregates over all traffic, not whether an answer was useful.

## What to measure

Start with RED signals: request rate, error rate and duration. Add RAG-specific signals:

- end-to-end duration and stage durations (`retrieval`, `generation`, `cache.lookup`, `cache.store`);
- input and output tokens;
- cache hits and misses;
- number of retrieved documents and empty retrievals;
- degraded answers and guardrail blocks by stage.

Look at percentiles, especially p95, rather than averages: one slow request in twenty barely changes the mean but ruins user experience.

## Prometheus metrics and labels

- **Counters** only increase (`rag_requests_total` with labels `status`, `cache_hit`, `degraded`; `rag_llm_tokens_total` with `kind=input|output`; `rag_empty_retrieval_total`; `rag_guardrail_blocks_total` with `stage`).
- **Histograms** store buckets and expose `_bucket`, `_sum`, `_count`, so `histogram_quantile()` gives p95 (`rag_request_duration_seconds`, `rag_stage_duration_seconds` with `stage`, `rag_retrieval_documents` with buckets around `top_k`). Buckets should match the expected range: seconds up to 10, document counts `1, 2, 3, 5, 10, 20`.
- **Labels** must be short enumerations (`status`, `stage`, `kind`, `cache_hit`, `degraded`). Question text, `user_id` or `session_id` create thousands of time series, slow Prometheus and consume memory; never put PII or identifiers in labels.
- Scrape `/metrics` from the service with Prometheus, show rates, p95, tokens, cache hits, empty retrievals and degraded share in Grafana. Example alert rules: error rate above 5% for 2 minutes, p95 above 5 seconds for 5 minutes, empty retrieval spike, degraded share above 10%. Thresholds are illustrative and should match SLOs.

## Diagnosing with metrics

If p95 grows while errors stay flat, compare stage p95 first. A long `retrieval.search` points to the vector database, a long `generation.llm` to context size or token count; a cache hit with no search explains an unexpectedly cheap request. Use structured logs and traces to find the individual request behind the aggregate.

## Where to go next

Read about [Tracing](../tracing/) for individual requests, [Reliability](../reliability/) for degraded answers, or return to the [Production RAG overview](../).
