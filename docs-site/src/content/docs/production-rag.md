---
title: "Production RAG: caching, security, reliability and tracing"
description: "Learn what production RAG adds around retrieval: semantic caching, dialog history, access control, guardrails, PII masking, retries, monitoring and tracing."
---

A production RAG system does more than retrieve chunks and call an LLM. Repeated questions cost money, follow-up questions depend on dialog history, retrieved documents may belong to another department, external services fail, and a slow answer needs a trace that shows which stage took time. This page is a map of the practices; runnable production examples are not included in the public repository revision yet.

## How the layers fit

The course builds one base `RAGPipeline` that retrieves documents and generates an answer, then wraps it with small layers. Most layers expose the same `generate` method and can be combined in different orders; the answer type `RAGAnswer` is shared between them: text, documents, `input_tokens`, `output_tokens`, `cache_hit`, `degraded`, `metadata` and `timings_ms`.

- `CachedPipeline` checks the semantic cache before the inner pipeline and stores a normal answer after generation.
- `ChatRAG` keeps session history, rewrites a follow-up into a standalone query and calls the inner pipeline; `AnswerPresenter` adds citations, sources, related questions and warnings.
- `GuardedPipeline` masks PII, checks input and output guardrails, applies the user's access filter before retrieval and returns a safe refusal on a block or guardrail error.
- `ResilientRAG` retries transient errors, uses optional fallbacks, sets `degraded=True` and returns an honest message when retrieval is unavailable instead of calling the LLM with an empty context.
- `MonitoredPipeline` measures any pipeline and updates Prometheus metrics without changing its behavior.
- `TracedPipeline` creates the root span and lets every layer add child spans through a shared `Tracer`; `MLflowTracer` writes them to MLflow.

## Topics in this module

- [Semantic caching](./semantic-cache/): Redis Stack vector index with `FT.CREATE` and `FT.SEARCH`, `FLAT` cosine distance, threshold tuning, TTL, fail-open behavior and degraded answers.
- [Dialog RAG](./chat/): session history with `InMemoryChatHistory`, query rewriting with `FollowUpRewriter`, `ChatRAG`, citations and source cards, related questions, notices and feedback.
- [Security](./security/): ACL filters in Qdrant before generation, PII masking with Presidio, NeMo Guardrails input and output rails, prompt injection defenses, fail-closed refusals and answer metadata.
- [Reliability](./reliability/): retry policy for transient errors, backoff and jitter, fallback answers, `ResilientLLM`, `ResilientRetriever`, `ResilientRAG`, the `degraded` flag and honest failure when retrieval is unavailable.
- [Monitoring](./monitoring/): RED and RAG signals, Prometheus counters and histograms, low-cardinality labels, `RagMetrics` and `MonitoredPipeline`, PromQL, Grafana dashboard panels and alert rules.
- [Tracing](./tracing/): nested spans for one request, `Span` and `Tracer`, `MLflowTracer`, `TracedPipeline` redaction, OpenAI SDK auto-logging, OpenTelemetry, sampling and privacy.
- [Technology choices](./technology-choices/): embeddings, stores by role, web search and extraction, orchestration, safety tools, monitoring and experiments, OCR and ready frameworks.

## Where to go next

Return to [RAG evaluation](../evaluation/) to measure changes on a golden dataset, or to [Canonical RAG](../canonical-rag/) for the base pipeline behind these practices.
