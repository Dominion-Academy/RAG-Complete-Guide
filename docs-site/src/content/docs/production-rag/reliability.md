---
title: "RAG reliability: retries, fallback answers and degraded mode"
description: "Make RAG resilient: retry transient errors with backoff and jitter, use fallback answers, mark degraded responses and fail honestly without context."
---

Production systems expect timeouts, `429` and `503` responses, unavailable vector databases and failed embedding downloads. A retry loop alone is not enough: an endless `while True` turns a provider outage into a traffic storm. The course example separates transient failures, fallback responses and the `degraded` contract.

```mermaid
flowchart LR
  Q["Query"] --> R["Retrieve with retries"]
  R -- "unavailable" --> D1["Degraded message, no LLM call"]
  R -- "ok" --> L["LLM with retries"]
  L -- "ok" --> A["Normal answer, degraded=False"]
  L -- "failed" --> D2["Fallback answer, degraded=True"]
```

## Retry policy

- Retry transient errors: timeouts, connection errors, HTTP `408`, `409`, `425`, `429` and `5xx`. Authentication and permission errors `400`, `401`, `403` are fatal and fail immediately.
- Use exponential backoff with jitter and a delay cap. The course policy uses three attempts by default, a base delay of 0.5 seconds, a maximum delay of 4 seconds and jitter to spread retries. The delay before attempt `n` grows exponentially and a random component avoids synchronized retries from many clients.
- Keep the number of attempts small; every extra attempt adds latency and cost. Record `attempts` and the error type for logs and metrics.

## Fallback and degraded answers

- When the LLM is still unavailable after retries, return a fallback answer (for example "Сервис временно недоступен..." or a template response) and set `degraded=True`. The caller can show a warning, metrics count the degraded share and the cache does not store degraded answers as normal answers.
- When the retriever fails and has no fallback, return an honest message and do not call the LLM. A model with an empty context can invent an answer; metadata records the failed stage as `retrieval`.
- If a fallback retriever exists and returns documents, answer from them with `degraded=True` and `available=True`. The response metadata records attempts for retrieval and generation separately.
- Circuit breakers, half-open probes and dead-letter queues are common in larger systems, but they are not implemented in the course example; do not assume they are present.

## Operational checklist

- Set timeouts on every network call to the LLM, search services and vector database.
- Retry only errors that can recover; never retry a bad API key or forbidden request.
- Decide which failure gets a user-visible warning and which ends in a safe refusal.
- Count retries and degraded answers in metrics and inspect them in traces, not only in text logs.
- Test failure scenarios: two timeouts followed by success, an unavailable model with fallback, an unavailable retriever without an LLM call.

## Where to go next

Read about [Monitoring](../monitoring/) degraded and error metrics, [Tracing](../tracing/) failed stages, or return to the [Production RAG overview](../).
