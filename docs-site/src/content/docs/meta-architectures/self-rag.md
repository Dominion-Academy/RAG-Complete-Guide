---
title: "Self-RAG: the model checks its own answer"
description: "See how Self-RAG decides whether retrieval is needed, critiques relevance, support and usefulness, and regenerates answers when checks fail."
---

Self-RAG makes the model check its own work. Before answering it decides whether retrieval is needed; after generating an answer it asks the LLM to critique the answer against the retrieved documents and regenerates if the critique fails.

## How it works

`SelfRAG` in `src/meta_architectures/self_rag.py` runs these steps:

1. **Decide retrieval.** The LLM returns JSON with a `retrieve` flag. For simple questions that do not need documents, the model answers directly without searching.
2. **Retrieve and answer.** The retriever finds documents, builds a context and the model generates an answer using only that context.
3. **Critique.** The LLM returns JSON booleans: `relevant` (documents match the question), `supported` (the answer is supported by the documents) and `useful` (the answer is useful and clear).
4. **Regenerate if needed.** If the answer is not both relevant and supported, the model gets the critique as feedback and tries again, up to `max_attempts=2`.

The result object contains `need_retrieval`, `attempts`, the three critique fields and the answer text.

## Run the demo

```bash
uv run python -m src.modules.meta_architectures.self_rag
```

The demo prints `Нужен поиск`, `Попыток`, the critique line `Критика: relevant=..., supported=..., useful=...` and the answer. It needs Qdrant (`docker compose up -d qdrant`), the embedding model on first run and LLM credentials in `.env`. The demo script exists in the repository even though the original README table did not list it.

## Source files

- [self_rag.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/meta_architectures/self_rag.py)
- [src/meta_architectures/self_rag.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/meta_architectures/self_rag.py)
- [common.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/meta_architectures/common.py)

## Where to go next

Return to the [meta-architectures overview](../) to compare all approaches or go back to [the guide home](../../).
