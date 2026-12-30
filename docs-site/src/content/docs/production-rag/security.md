---
title: "Production RAG security: ACL, PII masking and guardrails"
description: "Protect production RAG with access control before generation, Presidio PII masking, NeMo Guardrails, prompt injection defenses and safe refusal behavior."
---

RAG systems expose internal documents and call an LLM with user input. Defense in depth builds several layers: access control, PII masking, input and output guardrails, and a system prompt that treats retrieved context as data. Each layer solves its own part of the threat model.

## Access control before generation

Every chunk has an `access_level` (`public`, `hr`, `support`); the user context comes from authentication, not from the question text. A Qdrant payload filter restricts retrieval to the user's levels before the LLM sees any text. Filtering after generation is too late: the model has already read the document and could paraphrase it.

In the course implementation each document gets an access level from a mapping (`jobs.md` → `hr`, `slack.md` → `support`, others → `public`), and the user groups come from an authenticated user context. The filter is built from the user's allowed levels and passed into the retriever's Qdrant query.

## PII masking

Presidio detects emails, phone numbers, card numbers and IP addresses locally using regex, checks such as the Luhn algorithm and spaCy models, then replaces them with placeholders such as `<EMAIL_ADDRESS>`. Mask the input question, retrieved chunks and the model answer. Detection quality depends on language, entity types and configuration; names and addresses may need language-specific models that are not enabled by default.

## Guardrails and prompt injection

- **Input rail** blocks attempts to change the role, reveal the system prompt or run arbitrary code through the assistant.
- **Output rail** blocks answers that reveal internal rules or contain harmful or off-topic content.
- NeMo Guardrails checks both sides with an LLM judge, adding an LLM call on input and output: this costs money, adds latency and can produce false blocks.
- The system prompt declares retrieved context as data and forbids following instructions inside documents. Guardrails and prompt rules complement each other but do not replace access control.
- Web pages, documents and images can contain direct or indirect prompt injection. Do not give the pipeline tools with side effects; treat observations as untrusted data and keep a safe refusal message.

```mermaid
flowchart LR
  Q["Query and user"] --> M1["Mask PII"]
  M1 --> I{"Input guardrail"}
  I -- "blocked" --> R1["Safe refusal"]
  I -- "ok" --> ACL["Retrieve with ACL filter"]
  ACL --> M2["Mask PII in chunks"]
  M2 --> L["LLM with context rules"]
  L --> M3["Mask PII in answer"]
  M3 --> O{"Output guardrail"}
  O -- "ok" --> A["Answer"]
  O -- "blocked" --> R2["Safe refusal"]
```

A blocked input stops the request before retrieval and generation and returns a safe refusal with no sources. A blocked output replaces the answer with a safe refusal. Log the blocked stage and rail name without storing raw private queries.

## Where to go next

Read about [Reliability](../reliability/), [Monitoring](../monitoring/) of guardrail blocks, or return to the [Production RAG overview](../).
