---
title: "Production RAG security: ACL, PII masking and guardrails"
description: "Protect production RAG with access control before generation, Presidio PII masking, NeMo Guardrails, prompt injection defenses and safe refusal behavior."
---

RAG systems expose internal documents and send user input to an LLM. Defense in depth builds several layers: access control, PII masking, input and output guardrails, and a system prompt that treats retrieved context as data. Each layer covers its own part of the threat model.

What the system protects: the knowledge base and personal data, access boundaries between departments and tenants, system instructions and configuration, the LLM budget and the service reputation. The threats are direct prompt injection from the user, indirect injection hidden in a document, email or web page, PII leaking into prompts, cache or logs, access to another department's chunks and resource abuse through long prompts or call loops.

## Access control before generation

Every chunk has an `access_level` (`public`, `hr`, `support`); the user context comes from authentication, not from the question text. In the course implementation `jobs.md` gets `hr`, `slack.md` gets `support`, other documents get `public`. A `UserContext` carries a user id and a tuple of groups.

`AccessPolicy.allowed_levels(user)` returns the public level plus the user groups, and `build_filter(user)` builds a Qdrant filter: `FieldCondition(key="access_level", match=MatchAny(any=levels))`. `AccessControlledRetriever.for_user(user)` returns a scoped retriever that passes this filter into `retrieve(query, top_k, query_filter=...)`. Filtering inside the store restricts retrieval to the user's levels before the LLM sees any text.

Filtering after retrieval is unsafe for two reasons: the model has already read forbidden text and could paraphrase it, and removing forbidden chunks from a fixed `top_k` list can leave fewer results than an allowed document that never made it into the list.

## PII masking

Presidio finds personal data locally without an LLM call. The analyzer combines regular expressions, checksum checks such as the Luhn algorithm for card numbers and spaCy NER models; the anonymizer replaces matches with placeholders such as `<EMAIL_ADDRESS>`.

`PresidioPiiMasker` in the course example is configured for four entity types: `EMAIL_ADDRESS`, `PHONE_NUMBER`, `CREDIT_CARD` and `IP_ADDRESS`, with the `en` language model `en_core_web_sm` and phone recognizers for the RU and US regions. `mask_text` returns the masked text and the list of found entity types; `mask_documents` copies only chunks whose text changed. Names, addresses and other languages need models and recognizers that are not enabled by default, so detection quality depends on the language, entity types and configuration.

Presidio runs in three places: masks the input question before the input rail and retrieval, masks retrieved chunks before the LLM and masks the model answer before the output rail. The number of changed chunks is stored in `masked_documents`.

## Guardrails and prompt injection

- **Input rail** blocks attempts to change the role, reveal the system prompt or run arbitrary code through the assistant.
- **Output rail** blocks answers that reveal internal rules or contain harmful or off-topic content.
- **NeMo Guardrails** checks both sides with an LLM judge, adding an LLM call on input and output: this costs money, adds latency and can produce false blocks or miss a disguised injection.
- The system prompt declares retrieved context as data and forbids following instructions inside documents; it also requires answering only from context and in the question language. Guardrails and prompt rules complement each other but do not replace access control.
- Web pages, documents and images can contain direct or indirect prompt injection. Do not give the pipeline tools with side effects; treat observations as untrusted data and keep a safe refusal message.

The course configuration uses the ready flows `self check input` and `self check output` with prompts that ask the judge to answer `Yes` or `No`. NeMo parses the first two words and treats `Yes` and `unsafe` as a block. `NeMoGuardrailChecker` loads the YAML configuration, replaces the placeholder model with the course LLM settings and calls `Guardrails.check` with `RailType.INPUT` or `RailType.OUTPUT`. The result becomes a `GuardrailDecision` with `blocked`, `modified`, `content` and `rail`.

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

`GuardedPipeline.generate(query, user)` runs the steps in order:

1. Mask PII in the query, check the masked text with the input rail. A block or an exception returns a safe refusal with `blocked=True`, `blocked_stage="input"` and, when available, `rail` or `guardrail_error`. Retrieval and the LLM are not called, and the raw email never reaches the judge model.
2. Retrieve with the user's ACL filter. A masker error while masking the retrieved chunks returns a safe refusal with `blocked_stage="retrieval"`; this path is fail-closed.
3. Mask PII in retrieved chunks and build the prompt with the security system prompt.
4. Generate an answer, mask PII in it and check it with the output rail. A block or error returns a safe refusal with `blocked_stage="output"` while keeping the token counts of the generated answer.

A normal answer keeps the masked documents and metadata: `blocked=False`, `input_modified`, `output_modified`, `masked_input_entities`, `masked_output_entities`, `masked_retrieval_entities`, `masked_documents` and the combined `masked_entities` list. The pipeline also records the spans `security.input_check`, `retrieval.search`, `security.retrieval_mask`, `generation.llm` and `security.output_check`; guardrail errors are recorded with the exception and error status.

## Where to go next

Read about [Reliability](../reliability/), [Monitoring](../monitoring/) of guardrail blocks, or return to the [Production RAG overview](../).
