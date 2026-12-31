---
title: "RAG reliability: retries, fallback answers and degraded mode"
description: "Make RAG resilient: retry transient errors with backoff and jitter, use fallback answers, mark degraded responses and fail honestly without context."
---

Production systems expect timeouts, `429` and `503` responses, unavailable vector databases and failed embedding downloads. A retry loop alone is not enough: an endless `while True` turns a provider outage into a traffic storm. The course example separates transient failures, fallback responses and the `degraded` contract in `ResilientLLM`, `ResilientRetriever` and `ResilientRAG`.

```mermaid
flowchart LR
  Q["Query"] --> R["Retrieve with retries"]
  R -- "unavailable" --> D1["Degraded message, no LLM call"]
  R -- "ok" --> L["LLM with retries"]
  L -- "ok" --> A["Normal answer, degraded=False"]
  L -- "failed" --> D2["Fallback answer, degraded=True"]
```

## Retry policy

- Retry transient errors: `TimeoutError`, `ConnectionError` and exceptions with `status_code` in `408`, `409`, `425`, `429` or `5xx`. Authentication and permission errors `400`, `401`, `403` and other exceptions are fatal and fail immediately.
- `RetryPolicy` defaults: `max_attempts=3`, `base_delay=0.5` seconds, `max_delay=4.0` seconds and `jitter=0.25`. The delay grows exponentially from the attempt number, is capped at `max_delay` and gets a random addition up to a quarter of the delay so clients do not retry in lockstep. The `on_retry` callback receives the next attempt, the error and the delay.
- After the last attempt `retry_call` raises `DependencyUnavailableError` with the attempt count and the original error in the chain. Keep the number of attempts small: every extra attempt adds latency and cost. Record `attempts` and the error text for logs and traces; the sleeper is injectable, which keeps tests fast.

## Fallback and degraded answers

`LLMOutcome` and `RetrievalOutcome` add `degraded`, `attempts`, `error` and, for retrieval, `available` to the result.

- **LLM.** `ResilientLLM(primary, fallback=None, policy=None, sleeper=...)` retries the primary model and returns `LLMOutcome` with `degraded=False` and the actual attempt count on success. When all attempts fail and a fallback exists, it calls the fallback, for example `TemplateFallbackLLM` with the text "Сервис временно недоступен. Попробуйте повторить запрос позже." and zero tokens, and returns `degraded=True` with the error text. Without a fallback, or when the fallback also fails, it raises `DependencyUnavailableError` and attaches the attempt count. `generate_answer` returns only the answer for interface compatibility.
- **Retriever.** `ResilientRetriever(base_retriever, fallback=None, policy=None, sleeper=...)` returns `RetrievalOutcome` from `retrieve_with_status`. If the primary fails and the fallback returns documents, the outcome has `degraded=True`, `available=True` and the fallback documents. If there is no fallback, the outcome has `documents=[]`, `degraded=True` and `available=False` with the primary error; when the fallback also fails, the error text combines both failures.
- **Pipeline.** `ResilientRAG.generate` writes the span `resilient.retrieval` and stores `attempts_retrieval` and `error_retrieval`. When retrieval is unavailable it returns the message "Не удалось получить контекст из базы знаний. Попробуйте позже.", empty documents, `degraded=True`, `metadata["stage"]="retrieval"` and `attempts_llm=0`. The LLM is not called: an empty context must not replace an unavailable search. Otherwise it builds messages and calls `ResilientLLM` under the span `resilient.generation`. If generation fails without a fallback, the answer is "Не удалось получить ответ от модели. Попробуйте позже." with the retrieved documents, `degraded=True` and `stage="generation"`. A fallback LLM answer is returned with `degraded=True` and `stage="degraded"`. Metadata also stores `attempts_llm` and `error_llm`. A normal answer has `stage="ok"`.

When the retriever uses a fallback and returns documents, the pipeline still calls the LLM; the final answer is marked `degraded=True` because part of the context may be incomplete. `CachedPipeline` does not store degraded answers, and monitoring counts their share.

Circuit breakers, half-open probes and dead-letter queues are common in larger systems, but they are not implemented in the course example; do not assume they are present.

## Operational checklist

- Set timeouts on every network call to the LLM, search services and vector database.
- Retry only errors that can recover; never retry a bad API key or forbidden request.
- Decide which failure gets a user-visible warning and which ends in a safe refusal.
- Count retries and degraded answers in metrics and inspect them in traces, not only in text logs.
- Test failure scenarios: two timeouts followed by success, an unavailable model with fallback, an unavailable retriever without an LLM call, and a failing fallback.

## Where to go next

Read about [Monitoring](../monitoring/) degraded and error metrics, [Tracing](../tracing/) failed stages, or return to the [Production RAG overview](../).
