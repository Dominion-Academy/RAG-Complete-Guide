---
title: "Agentic RAG: tools, planning and self-checks"
description: "Learn how Agentic RAG lets the model choose tools such as document search and a calculator, observe results and finish with an answer."
---

Agentic RAG gives the model a set of tools and lets it decide which tool to call next. Instead of a fixed retrieve-then-answer sequence, the model plans steps, observes tool results and continues until it can finish.

## How it works

`AgenticRAG` in `src/meta_architectures/agentic_rag.py` runs up to `max_steps=5` steps. The model receives a description of the available tools and returns JSON with either:

- `{"action": "tool", "tool": "tool_name", "input": "..."}` to call a tool;
- `{"action": "finish", "answer": "..."}` to return the final answer.

The demo defines two tools:

- `search_docs`: searches the helpdesk knowledge base through the retriever (`top_k=2`) and returns formatted excerpts up to 2000 characters.
- `calculator`: evaluates an arithmetic expression and returns the result as a string.

After each tool call the observation is added to the conversation, so the next model step sees what happened. When the step limit is reached, a final prompt asks the model to answer from everything collected.

## Run the demo

```bash
uv run python -m src.modules.meta_architectures.agentic_rag
```

The script prints every step as `action(name=..., input=...) -> observation` and then the final answer. It needs Qdrant (`docker compose up -d qdrant`), the embedding model on first run and LLM credentials in `.env`. The calculator evaluates the expression returned by the model with Python `eval`; this is fine for a local demo, but do not expose it in production.

## Source files

- [agentic_rag.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/meta_architectures/agentic_rag.py)
- [src/meta_architectures/agentic_rag.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/meta_architectures/agentic_rag.py)
- [common.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/meta_architectures/common.py)

## Where to go next

Read how the model checks and regenerates its own answer in [Self-RAG](../self-rag/).
