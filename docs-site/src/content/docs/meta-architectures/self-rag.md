---
title: "Self-RAG: checking retrieval and critiquing its own answer"
description: "See how Self-RAG decides whether retrieval is needed, critiques relevance, support and usefulness, and regenerates an answer when relevance or support fails."
---

Self-RAG makes the model check its own work. Before answering it decides whether retrieval is needed; after generating an answer it asks the LLM to critique the answer against the retrieved documents and regenerates if the critique fails. The repository implements this with explicit prompts and JSON checks rather than a specially trained Self-RAG model.

```mermaid
flowchart LR
  Q["Question"] --> D{"Retrieve?"}
  D -- "no" --> A1["Direct answer"]
  D -- "yes" --> R["Retrieve top-k and draft"]
  R --> C{"relevant and supported?"}
  C -- "yes" --> A2["Return answer"]
  C -- "no" --> F["Append critique feedback"]
  F --> R
```

## How it works

`SelfRAG` in `src/meta_architectures/self_rag.py` runs these steps with `top_k=5`, `max_chars=8000` and `max_attempts=2`:

1. **Decide retrieval.** The LLM returns JSON with a `retrieve` flag. For simple questions that do not need documents, the model answers directly without searching; the result has `need_retrieval=False`, `attempts=1` and empty critique fields. Invalid JSON defaults to `retrieve=True`, so the system searches rather than answers from memory.
2. **Retrieve and answer.** The retriever finds documents, builds a context within `max_chars` and the model generates an answer using only that context.
3. **Critique.** The LLM returns JSON booleans: `relevant` (documents match the question), `supported` (the answer is supported by the documents) and `useful` (the answer is useful and clear). If the critique JSON is invalid, the default is `relevant=True, supported=False, useful=False`, which forces another attempt.
4. **Regenerate if needed.** If the answer is not both relevant and supported, the model gets the critique line as feedback appended to the prompt and tries again, up to `max_attempts=2`. The `useful` flag is recorded but does not by itself trigger a retry.

The result object contains `need_retrieval`, `attempts`, the three critique fields and the answer text. Each attempt costs a generation call and a critique call, plus the initial routing call, so Self-RAG is more expensive than one-shot RAG. The judge is the same LLM and can be wrong; inspect critique results on a labeled set before trusting them.

## Run the demo

```bash
uv run python -m src.modules.meta_architectures.self_rag
```

The demo asks "Что произойдёт, если клиент использует эмодзи из чёрного списка в негативном тикете?" and prints `Нужен поиск`, `Попыток`, the critique line `Критика: relevant=..., supported=..., useful=...` and the answer. It needs Qdrant (`docker compose up -d qdrant`), the embedding model on first run and LLM credentials in `.env`.

## Source files

- [self_rag.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/meta_architectures/self_rag.py)
- [src/meta_architectures/self_rag.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/meta_architectures/self_rag.py)
- [common.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/meta_architectures/common.py)

## Where to go next

Return to the [meta-architectures overview](../) to compare all approaches or go back to [the course home](../../).
