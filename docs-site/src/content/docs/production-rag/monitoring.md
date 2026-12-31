---
title: "Monitoring RAG: Prometheus metrics, dashboards and alerts"
description: "Monitor production RAG with Prometheus: RED and RAG metrics, p95 stage latency, low-cardinality labels, Grafana dashboards and alert rules."
---

Monitoring collects numbers about the service and compares them with expected values. It answers what is happening now and what changed after a release. It does not replace evaluation on a golden dataset, which checks whether answers are correct, or tracing of one request, which shows the path of a single query. A metric is a measured number such as `rag_requests_total`; labels split it into short groups such as status `ok` or `error`; measurements over time form a time series.

## What to measure

A normal web service starts with RED signals: request rate, error rate and duration. A RAG service can return HTTP 200 and a confident wrong answer when retrieval found nothing and the model generated text from an empty context. Add RAG-specific signals:

| Signal | What it shows |
|---|---|
| Request and error rate | Requests per second and the share that failed with an exception |
| End-to-end duration | Time of the whole request |
| Stage duration | Separate `retrieval`, `generation`, `cache.lookup`, `cache.store` |
| LLM tokens | Input and output tokens used for cost |
| Cache hits | Answers from the semantic cache and misses |
| Retrieved documents | How many documents retrieval returned |
| Empty retrievals | Requests where retrieval found no documents |
| Degradation | Answers from fallback or without context |
| Guardrail blocks | Requests stopped by checks and the stage |

Stage durations matter separately from total duration: when every request slows from 2 to 8 seconds, the total shows only that it became slower, while stage metrics point to the vector database, network or embeddings for `retrieval` and to the provider or context size for `generation`. Averages hide slow requests; use percentiles, for example p95, the duration under which 95% of requests finish.

## Prometheus metrics and labels

Prometheus stores measurements as metric name plus labels. Metric types follow the meaning:

- **Counter** only increases: requests, errors, tokens, blocked checks. `rate()` turns it into a per-second speed; `_total` is the naming convention. A gauge can go up and down, for example requests in flight.
- **Histogram** stores observations in buckets with an upper bound `le` plus `_sum` and `_count`; `histogram_quantile()` computes percentiles. Default duration buckets cover 0.005 to 10 seconds, which suits requests. Document counts need their own buckets: for `top_k=5` the default buckets would put every value into the first bucket.
- **Labels** must be short enumerations with a small number of values: `status`, `stage`, `kind`, `cache_hit`, `degraded`. Every combination creates a time series; question text, `user_id` or `session_id` create thousands of series, slow Prometheus and consume memory. Labels are also visible to everyone with monitoring access, so personal data and identifiers never go there. Details of one request belong in structured logs and traces linked by request id.

`RagMetrics` from the course implementation supports a custom `CollectorRegistry` for tests and uses the global `REGISTRY` by default:

| Metric | Type | Labels | What it shows |
|---|---|---|---|
| `rag_requests_total` | Counter | `status`, `cache_hit`, `degraded` | Requests by status, cache hit and degradation |
| `rag_request_duration_seconds` | Histogram | none | End-to-end request duration |
| `rag_stage_duration_seconds` | Histogram | `stage` | Stage durations from `timings_ms` |
| `rag_llm_tokens_total` | Counter | `kind` (`input`/`output`) | LLM tokens spent |
| `rag_retrieval_documents` | Histogram | none | Documents in the answer; buckets `0, 1, 2, 3, 5, 10, 20` |
| `rag_empty_retrieval_total` | Counter | none | Requests with no documents, no cache hit and no guardrail block |
| `rag_guardrail_blocks_total` | Counter | `stage` | Blocked requests by stage |

`observe_answer` increments `rag_requests_total` with status `ok`, observes total duration, converts each stage duration from milliseconds to seconds, adds tokens only when they are positive, observes the document count and increments `rag_empty_retrieval_total` only when there are no documents, no cache hit and no `blocked` flag. Blocked answers increment `rag_guardrail_blocks_total` with `blocked_stage` or `guardrails`. `observe_error` increments the error status with `cache_hit="false"` and `degraded="false"`; its `stage` argument is kept for the signature but is not a label, so the stage and exception text stay in logs and traces.

`MonitoredPipeline(inner, metrics)` wraps any object with `generate`: on an exception it calls `observe_error` and re-raises, otherwise it measures the duration and calls `observe_answer`. `start_metrics_server(metrics, port)` exposes `/metrics` over HTTP; the default port in the course settings is `8002`. The text response contains `# HELP` and `# TYPE` lines and all histogram buckets.

## Prometheus and PromQL

Prometheus scrapes `/metrics` every 5 seconds and evaluates alert rules with the same interval. The course configuration scrapes the job `production-rag` at `host.docker.internal:8002`; the Prometheus UI is published on port `9092`. On the targets page the `production-rag` target should be `UP` within a few seconds after the service starts; a `DOWN` target usually means the demo finished, port 8002 is closed or the container cannot reach the host.

Queries combine names, labels, functions and aggregations:

```text
sum by (status) (rate(rag_requests_total[1m]))
```

`rate(rag_requests_total[1m])` is the counter growth per second over the last minute, and `sum by (status)` adds values by status.

```text
histogram_quantile(0.95, sum(rate(rag_request_duration_seconds_bucket[5m])) by (le))
```

This is p95 of the full duration: `le` marks the bucket upper bound, `rate` measures bucket growth over 5 minutes, `sum ... by (le)` merges series by bound and `histogram_quantile` recovers the percentile. Adding `stage` to `by` gives the same calculation for each stage. Token rates use `sum by (kind) (rate(rag_llm_tokens_total[5m]))`; the error share divides the error rate by the total request rate. The `rate` window should cover several scrape cycles: a short window gives a ragged graph, a long one smooths spikes.

## Grafana dashboard

Grafana builds graphs from a data source and does not collect or store metrics itself. In the course stack provisioning creates the Prometheus data source with `uid: prometheus` and the internal URL `http://production_prometheus:9090`; inside Docker the service name and internal port replace `localhost:9092`. The dashboard provider reads JSON files from a folder named `Production RAG` every 10 seconds and loads the dashboard with `uid: production-rag`, titled `Production RAG`. The UI is available on port `3001`.

The dashboard has eight panels:

| Panel | What it shows |
|---|---|
| Requests per second by status | Traffic and errors over time |
| Error share | Errors divided by all requests, guarded with `clamp_min(..., 1e-9)` |
| Request duration p50/p95 | Median and tail latency |
| Stage duration p95 | Which stage slows down, grouped by `stage` |
| LLM tokens per second | Token spend by `input` and `output` |
| Cache hits and misses | Share of answers from cache by `cache_hit` |
| Empty retrievals | Rate of requests without documents |
| Guardrail blocks and degradation | Blocks by `stage` and answers with `degraded="true"` |

The monitoring demo sends four questions through `RagMetrics` and a cached pipeline, so it produces both misses and hits, and keeps `/metrics` available for a configurable number of seconds. The synthetic activity generator `monitoring_activity` runs a fake pipeline through `MonitoredPipeline` with weighted scenarios: normal 42, cache hit 30, empty retrieval 10, degraded 8, guardrail block 5 and error 5. It can limit the number of requests, set the interval, seed the random generator and choose the metrics port. Panels stay empty until Prometheus has scraped a running `/metrics` endpoint at least once.

## Alerts

Prometheus evaluates alert rules and moves them to `firing` when the condition has held long enough. The course group `production_rag` contains four rules with severity `warning` and service `production-rag`:

| Alert | Condition | `for` |
|---|---|---|
| `ProductionRagHighErrorRate` | Error share over 5 minutes above 5% | 2 minutes |
| `ProductionRagHighLatency` | p95 full duration over 5 minutes above 5 seconds | 5 minutes |
| `ProductionRagEmptyRetrievalSpike` | Empty retrieval rate over 5 minutes above 0.2 per second | 5 minutes |
| `ProductionRagDegradedSpike` | Degraded share over 5 minutes above 10% | 5 minutes |

`for` keeps the rule in `pending` until the condition survives the whole interval: one slow request does not wake anyone, sustained degradation does. `clamp_min(..., 1e-9)` in denominators avoids `NaN` while there is no traffic. The thresholds are demonstration values; in a real service they come from SLOs and the error budget, and every alert needs a concrete next step for the on-call engineer. The course shows alert states in Prometheus; in production Alertmanager sits next to Prometheus and sends notifications to email, a messenger or PagerDuty.

## Diagnosing with metrics

If p95 grows while errors stay flat, compare stage p95 first. A long `retrieval` points to the vector database, network or embeddings; a long `generation` points to the LLM provider or context size; a cache hit with no search explains an unexpectedly cheap request. Metrics show the aggregate; structured logs and traces show the individual request behind it.

## Where to go next

Read about [Tracing](../tracing/) for individual requests, [Reliability](../reliability/) for degraded answers, or return to the [Production RAG overview](../).
