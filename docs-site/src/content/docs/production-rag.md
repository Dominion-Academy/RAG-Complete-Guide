---
title: "Production RAG: caching, security, reliability and tracing"
description: "Learn what production RAG adds around retrieval: semantic caching, dialog history, access control, guardrails, PII masking, retries, monitoring and tracing."
---

A production RAG system does more than retrieve chunks and call an LLM. Repeated questions cost money, follow-up questions depend on dialog history, retrieved documents may belong to another department, external services fail, and a slow answer needs a trace that shows which stage took time. This page is a map of the practices; runnable production examples are not included in the public repository revision yet.

## Topics in this module

- [Semantic caching](./semantic-cache/): caching answers by question meaning with RedisVL, distance thresholds, TTL, tenant isolation and fail-open behavior.
- [Dialog RAG](./chat/): session history, rewriting follow-ups into standalone queries, answer cards and feedback.
- [Security](./security/): access control before generation, PII masking with Presidio, NeMo Guardrails, prompt injection and safe refusal.
- [Reliability](./reliability/): retries for transient errors, backoff and jitter, fallback answers, the `degraded` flag and honest failure when retrieval is unavailable.
- [Monitoring](./monitoring/): RED and RAG metrics in Prometheus, low-cardinality labels, dashboards and alerts.
- [Tracing](./tracing/): spans for one request, MLflow Tracing and OpenTelemetry, sampling, privacy and connecting traces with metrics and logs.
- [Technology choices](./technology-choices/): embeddings, stores by role, web search and extraction, orchestration, safety and evaluation tools.

## Where to go next

Return to [RAG evaluation](../evaluation/) to measure changes on a golden dataset, or to [Canonical RAG](../canonical-rag/) for the base pipeline behind these practices.
