---
title: "Tracing RAG: spans, MLflow Tracing and OpenTelemetry"
description: "Trace one RAG request with nested spans: cache lookup, retrieval, generation and model calls; MLflow Tracing, OpenTelemetry, sampling and privacy."
---

Metrics show that p95 grew from 1.5 to 4 seconds, but not which stage or request caused it. A trace shows the path of one request: order, nesting, durations, inputs and outputs, and the place where an error happened. A trace consists of nested **spans**: `rag.request` is the root, with child spans for cache lookup, retrieval, generation and the model call.

```text
rag.request (CHAIN)
├─ cache.lookup (TASK)
├─ retrieval.search (RETRIEVER)
├─ generation.llm (LLM)
│  └─ Completions (CHAT_MODEL)
└─ cache.store (TASK)
```

On a cache hit only `rag.request` and `cache.lookup` with `cache_hit=True` remain; the pipeline, search and generation are not called. The trace shows the actual path rather than the intended architecture.

## OpenTelemetry and MLflow Tracing

OpenTelemetry defines a common interface for spans, context propagation and export through OTLP or a collector. GenAI semantic conventions standardize attribute names for model, provider, tokens, prompts and tool calls; names can change between versions. The course uses MLflow Tracing, which stores traces in the same experiment as evaluation runs, supports OpenTelemetry and has OpenAI SDK auto-logging. Custom pipeline stages need manual spans (`retrieval.search`, `generation.llm`, `cache.lookup`, `cache.store`, guardrail checks, query rewriting).

## Sampling, privacy and logs

- **Head sampling** keeps a fixed share of requests, for example 5% or one in a hundred; cost is predictable but rare errors may be missed. **Tail sampling** decides after the request finishes and can keep all errors and slow requests, but needs buffering and more setup.
- Metrics always count all requests; traces are sampled. Sampling cannot be used to calculate metrics.
- Never put raw PII, secrets or internal documents in span attributes or logs. The root trace wrapper records query and answer lengths and flags (`cache_hit`, `degraded`, document and token counts) by default and supports a redaction function. OpenAI auto-logging writes raw prompts and answers, so enable it only on synthetic data or with redaction. Mask PII in guardrail spans before recording.
- Put `trace_id` in structured logs together with the request id, so a slow metric or error leads to a log and then to the trace. Do not duplicate full prompts in logs if traces already store them.
- Anti-patterns: a span per streaming token, huge texts in attributes, spans left open on exceptions, inconsistent span names and types, raw PII in debug attributes.
- Platforms: MLflow Tracing (already in the course stack), OpenLIT, Langfuse, Arize Phoenix and Opik differ in license and self-host complexity; choose by where data lives, access control and operational cost.

## Where to go next

Read about [Monitoring](../monitoring/) for aggregates, [Security](../security/) for PII rules, or return to the [Production RAG overview](../).
