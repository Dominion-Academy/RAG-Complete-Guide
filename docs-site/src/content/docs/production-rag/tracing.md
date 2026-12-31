---
title: "Tracing RAG: spans, MLflow Tracing and OpenTelemetry"
description: "Trace one RAG request with nested spans: cache lookup, retrieval, generation and model calls; MLflow Tracing, OpenTelemetry, sampling and privacy."
---

Metrics show that p95 grew from 1.5 to 4 seconds, but not which stage or request caused it. A trace shows the path of one request: order, nesting, durations, inputs and outputs, and the place where an error happened. It answers what happened to this particular request.

A **trace** is the history of one request from the user message to the answer. It consists of nested **spans**. A span describes one operation: start and end time, name, type, attributes, inputs and outputs, status. The span that started the whole request is the root; stage spans inside it are children. When generation calls the model through the OpenAI SDK, that call becomes a child span of generation:

```mermaid
flowchart LR
  R["rag.request"] --> C["cache.lookup"]
  R --> P["retrieval.search"]
  R --> G["generation.llm"]
  G --> O["Completions"]
```

A span carries its name and type such as `RETRIEVER`, `LLM`, `CHAIN`, `TASK`, `GUARDRAIL` or `CHAT_MODEL`, time, short attributes such as `top_k=5`, `documents_count=5`, `input_tokens=1859` and `cache_hit=false`, optional inputs and outputs, and status `OK` or `ERROR`. An exception inside a span records an error event and marks the span failed. Each trace has a `trace_id` that links the span tree with logs and other signals of the same request.

## Spans of a RAG request

In the course implementation a request passes through wrappers around the pipeline. `TracedPipeline` creates the root span, `CachedPipeline` checks and fills the semantic cache, `RAGPipeline` runs retrieval and generation. Every component receives the same tracer and adds its own spans.

For a request that misses the cache the tree looks like this:

```text
rag.request (CHAIN)
├─ cache.lookup (TASK)
├─ retrieval.search (RETRIEVER)
├─ generation.llm (LLM)
│  └─ Completions (CHAT_MODEL)
└─ cache.store (TASK)
```

- `rag.request` is the root span of the request. Its attributes and outputs hold `cache_hit`, `degraded`, `documents_count`, `input_tokens`, `output_tokens` and `answer_length`.
- `cache.lookup` shows the cache lookup: `cache_hit`, the distance to a close cached question and the outputs. `cache.store` shows whether the answer was stored and records the error class when storage failed.
- `retrieval.search` carries `top_k`, the number of found documents and the `sources` list. A span with five documents from `debug.md` and `slack.md` looks different from an empty retrieval.
- `generation.llm` carries the number of documents in the context and the spent tokens. The nested `Completions` span with type `CHAT_MODEL` comes from OpenAI SDK auto-logging: it shows the model, prompt, response and tokens, and cost when the model price is known.
- Guarded pipeline spans are `security.input_check`, `security.retrieval_mask` and `security.output_check` with type `GUARDRAIL`, plus `retrieval.search` and `generation.llm`. They record block and modification flags, the number of PII entities, masked documents and exceptions.
- Resilient pipeline spans are `resilient.retrieval` and `resilient.generation` with type `RETRIEVER` and `LLM`; they record attempts, availability, degradation, document count, tokens and errors.
- Chat spans are `chat.rewrite_query` with type `CHAIN`, which records the history length and the standalone query with token counts, and `chat.related_questions` with the number of sources and generated questions.

When the same question is asked again, the cache returns the saved answer and the inner pipeline is not called, so the trace has only two spans:

```text
rag.request (CHAIN)
└─ cache.lookup (TASK): cache_hit=True
```

The trace shows the actual path rather than the intended architecture. It also makes clear why the second request is fast: there is no retrieval, generation or model call.

## Tracer abstraction and MLflow

Components do not call MLflow directly; otherwise every class would change with the tracing platform and tests would need a server. The course defines two small abstract classes. `Span` can set an attribute, record inputs and outputs, save an exception and set error status. `Tracer` opens a span as a context manager with `name`, `span_type` and initial `attributes` and returns the current `trace_id`. `NoOpTracer` returns an empty span that ignores calls and a `None` trace id, so the same pipeline code works with tracing on and off.

`MLflowTracer` implements the interface over `mlflow.start_span`. On an exception inside a span it records the exception, sets error status and re-raises. `current_trace_id()` reads the active span or the last active trace id of the thread. `setup_mlflow_tracing(tracking_uri=None, experiment_name=None, enable_openai_autolog=False)` takes defaults from the production settings (`http://localhost:5000` and experiment `production-rag`), creates the experiment when it is missing, selects it and optionally calls `mlflow.openai.autolog()`. Auto-logging must be enabled before the first model call, otherwise the first calls do not appear in the trace.

`TracedPipeline(inner, tracer, redact=None)` wraps any object with `generate`. It opens the root span `rag.request` with type `CHAIN` and records the final flags and counts. Without `redact` it stores only `query_length` as input and `answer_length` as output together with counts, flags and tokens; raw question and answer text do not enter the trace. With a `redact` function it calls it for the question and the answer before recording, so secrets or personal data can be masked or replaced. `TracedPipeline` does not know the inner pipeline, so it can wrap `RAGPipeline`, `CachedPipeline`, `GuardedPipeline` or `ResilientRAG`. Attributes of the root span help filter requests, for example all traces with `degraded=true` or with `cache_hit=false` and many tokens; stage durations are in child spans.

## OpenTelemetry and MLflow Tracing

If every service implements tracing in its own way, changing the backend means changing code. **OpenTelemetry** defines a common interface for spans, context propagation and export through OTLP or a collector. Spans have the same fields: name, parent, time, attributes, events and status. Context propagation passes the active trace and span id to calls inside a function or another service, so HTTP calls, database queries, LLM calls and custom stages form one tree instead of separate records.

GenAI semantic conventions standardize attribute names for model, provider, tokens, prompts and tool calls; names can change between versions. MLflow Tracing stores traces in the same experiment as evaluation runs, supports OpenTelemetry and auto-instruments OpenAI SDK calls. It does not add meaningful spans for custom pipeline stages, so the course adds manual spans for retrieval, generation, cache, guardrails, query rewriting and related questions.

## Sampling, privacy and logs

- **Head sampling** keeps a fixed share of requests, for example 5% or one in a hundred; cost is predictable but rare errors may be missed. **Tail sampling** decides after the request finishes and can keep all errors and slow requests, but needs buffering and more setup.
- Metrics always count all requests; traces are sampled. Sampling cannot be used to calculate metrics.
- Never put raw PII, secrets or internal documents in span attributes or logs. The root trace wrapper records lengths and flags by default and supports a redaction function. OpenAI auto-logging writes raw prompts and answers, so enable it only on synthetic data or with redaction. Mask PII in guardrail spans before recording.
- Put `trace_id` in structured logs together with the request id, so a slow metric or error leads to a log and then to the trace. Do not duplicate full prompts in logs if traces already store them.
- Anti-patterns: a span per streaming token, huge texts in attributes, spans left open on exceptions, inconsistent span names and types, raw PII in debug attributes.
- Platforms: MLflow Tracing (already in the course stack), OpenLIT, Langfuse, Arize Phoenix and Opik differ in license and self-host complexity; choose by where data lives, access control and operational cost.

## Where to go next

Read about [Monitoring](../monitoring/) for aggregates, [Security](../security/) for PII rules, or return to the [Production RAG overview](../).
