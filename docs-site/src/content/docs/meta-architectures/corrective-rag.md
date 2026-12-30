---
title: "Corrective RAG: fixing bad retrieval"
description: "See how Corrective RAG grades retrieved documents as correct, incorrect or ambiguous and rewrites the query when retrieval fails."
---

Corrective RAG checks the result of retrieval before answering. If the documents are weak, it rewrites the query and searches again instead of passing bad context to the model.

## How it works

`CorrectiveRAG` in `src/meta_architectures/corrective_rag.py` retrieves the top documents, then asks the LLM to grade them with one of three labels:

- `correct`: the documents are relevant and sufficient; the pipeline answers using them.
- `incorrect`: the documents are irrelevant or do not contain the answer; the pipeline rewrites the query, retrieves again and replaces the old documents.
- `ambiguous`: the documents are partially relevant; the pipeline rewrites the query, retrieves extra documents and merges them with the originals, removing duplicates.

The rewrite prompt asks the model to keep the key entities and facts. If the model returns an unexpected label, the code treats it as `ambiguous`.

## Run the demo

```bash
uv run python -m src.modules.meta_architectures.corrective_rag
```

The demo prints `Метка` (`correct`, `incorrect` or `ambiguous`), the query actually used (`Использованный запрос`), the number of documents, their source file names and the final answer. It needs a running Qdrant (`docker compose up -d qdrant`), the embedding model on first run and LLM credentials in `.env`.

## Source files

- [corrective_rag.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/meta_architectures/corrective_rag.py)
- [src/meta_architectures/corrective_rag.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/meta_architectures/corrective_rag.py)
- [common.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/meta_architectures/common.py)

## Where to go next

When one retrieval pass is not enough, use [Iterative RAG](../iterative-rag/).
