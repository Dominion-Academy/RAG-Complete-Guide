---
title: "Corrective RAG: grading documents and fixing bad retrieval"
description: "See how Corrective RAG grades retrieved documents as correct, incorrect or ambiguous, rewrites the query once when retrieval fails and run the demo."
---

Retrieval often returns documents that look similar but do not answer the question: the user used different words, the embedding missed the passage, the document is outdated or the knowledge base has no answer. Corrective RAG (CRAG) checks the retrieved documents before generation. If they are weak, it rewrites the query and searches again instead of passing bad context to the model.

```mermaid
flowchart LR
  Q["Question"] --> R["Retrieve top-k chunks"]
  R --> G{"Grade documents"}
  G -- "correct" --> A["Generate from documents"]
  G -- "incorrect or ambiguous" --> W["Rewrite query and retrieve once"]
  W --> A
```

## How it works

`CorrectiveRAG` in `src/meta_architectures/corrective_rag.py` retrieves the top documents, then asks the LLM to grade them with one of three labels:

- `correct`: the documents are relevant and sufficient; the pipeline answers using them.
- `incorrect`: the documents are irrelevant or do not contain the answer; the pipeline rewrites the query, retrieves again and replaces the old documents.
- `ambiguous`: the documents are partially relevant; the pipeline rewrites the query, retrieves extra documents and merges them with the originals, removing duplicates by document id.

The rewrite prompt asks the model to keep the key entities and facts and return a short search query. If the model returns an unexpected label or invalid JSON, the code treats the result as `ambiguous`, so the answer gets more context instead of trusting an unclear verdict.

The implementation performs one rewrite and one second retrieval; it does not loop or make three attempts as production CRAG variants might. The evaluator is an LLM too and can grade a relevant set as incorrect or miss a weak one. Check the labels on labeled questions and tune the grading prompt when necessary; the final prompt still uses the original user question, while the context comes from the rewritten search.

## Run the demo

```bash
uv run python -m src.modules.meta_architectures.corrective_rag
```

The demo asks "Какой отдел придумал протокол про эмодзи?" and prints `Метка` (`correct`, `incorrect` or `ambiguous`), the query actually used (`Использованный запрос`), the number of documents, their source file names and the final answer. The label and sources depend on the model and its grading: on the bundled data the direct question often passes as `correct`, but another run can rewrite it and add documents. It needs a running Qdrant (`docker compose up -d qdrant`), the embedding model on first run and LLM credentials in `.env`.

## Source files

- [corrective_rag.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/meta_architectures/corrective_rag.py)
- [src/meta_architectures/corrective_rag.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/meta_architectures/corrective_rag.py)
- [common.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/meta_architectures/common.py)

## Where to go next

When one retrieval pass is not enough, use [Iterative RAG](../iterative-rag/).
