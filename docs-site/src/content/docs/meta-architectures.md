---
title: "Meta-architectures for RAG: when basic RAG is not enough"
description: "Compare adaptive, corrective, iterative, agentic and self-checking RAG, and see when putting all data in context is enough for a task."
---

Basic RAG retrieves chunks once and generates one answer. That fails when retrieval is unnecessary, when the retrieved documents are irrelevant, when the context is incomplete, or when a question needs several steps and tools. Meta-architectures add a loop or a decision around retrieval.

All examples in this section use the same helpdesk documents from `src/datasets/ai_helpdesk/data/`. Most of them call `create_helpdesk_retriever()` from `src/modules/meta_architectures/common.py`: it rebuilds the Qdrant collection `meta_architectures_helpdesk` with the multilingual embedding model `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2` and splits documents into chunks of up to 1200 characters. For these examples start Qdrant (`docker compose up -d qdrant`) and set `LLM_BASE_URL`, `LLM_MODEL` and `LLM_API_KEY` in `.env`.

## Comparison

| Approach | What it adds | When to use it |
|---|---|---|
| All Data in Context | No retrieval: the whole corpus goes into the prompt | Documents fit into the context window and change rarely |
| Adaptive RAG | A router decides between direct answer and vector search | Many simple questions do not need retrieval |
| Corrective RAG | Grades retrieved documents and rewrites the query when retrieval is wrong | Retrieval quality varies and bad queries are common |
| Iterative RAG | Checks whether context is sufficient and retrieves more when needed | Multi-step questions need facts from several documents |
| Agentic RAG | Lets the model call tools and observe results | Tasks need search plus calculations or other actions |
| Self-RAG | The model critiques its own answer and regenerates it when checks fail | Answers must be grounded in the retrieved documents |

## All Data in Context

`all_data_in_context.py` reads the helpdesk files and prints their count and total size. Then `AllDataInContextRAG` puts every document into the prompt and prints the answer with its input token count. Next `CompressedContextRAG` uses `FastEmbedReranker` to select only the documents that fit into `max_chars=8000` and generates an answer from that smaller context. The script shows the token cost of sending everything and one way to reduce it. It needs an LLM key but no Qdrant service.

## Run every example

```bash
uv run python -m src.modules.meta_architectures.all_data_in_context
uv run python -m src.modules.meta_architectures.adaptive_rag
uv run python -m src.modules.meta_architectures.corrective_rag
uv run python -m src.modules.meta_architectures.iterative_rag
uv run python -m src.modules.meta_architectures.agentic_rag
uv run python -m src.modules.meta_architectures.self_rag
```

The first run downloads the embedding and reranker models. Every script prints the fields described on its page and the final answer; all of them call the LLM and therefore need `.env` credentials.

## Source files

- [common.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/meta_architectures/common.py)
- [all_data_in_context.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/meta_architectures/all_data_in_context.py)
- [adaptive_rag.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/meta_architectures/adaptive_rag.py)
- [corrective_rag.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/meta_architectures/corrective_rag.py)
- [iterative_rag.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/meta_architectures/iterative_rag.py)
- [agentic_rag.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/meta_architectures/agentic_rag.py)
- [self_rag.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/meta_architectures/self_rag.py)

## Next pages

- [Adaptive RAG](../meta-architectures/adaptive-rag/)
- [Corrective RAG](../meta-architectures/corrective-rag/)
- [Iterative RAG](../meta-architectures/iterative-rag/)
- [Agentic RAG](../meta-architectures/agentic-rag/)
- [Self-RAG](../meta-architectures/self-rag/)
