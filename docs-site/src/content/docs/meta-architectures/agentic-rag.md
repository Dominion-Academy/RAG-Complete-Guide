---
title: "Agentic RAG: tools, planning and observing tool results"
description: "Learn how Agentic RAG lets the model choose tools such as document search and a calculator, observe results, recover from errors and finish within a step limit."
---

Agentic RAG gives the model a set of tools and lets it decide which tool to call next. Instead of a fixed retrieve-then-answer sequence, the model plans steps, observes tool results and continues until it can finish. This loop resembles ReAct (reasoning and acting); the demo implements it with a plain JSON protocol that works with any OpenAI-compatible model, without native tool calling.

```mermaid
flowchart LR
  Q["Question"] --> A["Agent LLM"]
  A --> T{"Action"}
  T -- "tool" --> U["Run search_docs or calculator"]
  U --> O["Observation added to history"]
  O --> A
  T -- "finish" --> F["Final answer"]
  T -- "max_steps or invalid JSON" --> G["Final prompt over observations"]
  G --> F
```

## How it works

`AgenticRAG` in `src/meta_architectures/agentic_rag.py` runs up to `max_steps=5` steps. A tool is an `AgentTool(name, description, run)` object; its description goes into the prompt, and the model returns JSON with either:

- `{"action": "tool", "tool": "tool_name", "input": "..."}` to call a tool;
- `{"action": "finish", "answer": "..."}` to return the final answer.

The parser tolerates extra text around the JSON by decoding from the first `{`. An unknown action, an empty `finish` answer or broken JSON ends the loop; the final prompt then asks the model to answer from the observations collected so far. An unknown tool name or an exception inside a tool becomes an observation string with the error, so the next step can see what went wrong and try another tool. Every tool call and observation is kept in a `steps` list.

The demo defines two tools:

- `search_docs`: searches the helpdesk knowledge base through the retriever (`top_k=2`) and returns formatted excerpts up to 2000 characters.
- `calculator`: evaluates an arithmetic expression with Python `eval` and returns the result as a string. `eval` is acceptable in a local demo, but a production tool needs an expression parser, an operation allowlist, timeouts and no access to the host environment.

## Run the demo

```bash
uv run python -m src.modules.meta_architectures.agentic_rag
```

The demo asks "В каком году основана AI HelpDesk? Возведи этот год в степень 5." and prints every step as `action(name=..., input=...) -> observation`, then the final answer. The model first calls `search_docs` to find the year and then `calculator` to raise it to the fifth power. A useful quirk of Python: `2019^5` is bitwise XOR and returns `2022`, while `2019**5` is exponentiation; in a course run the model noticed the small result and retried with `**`. The sequence depends on the model, and if the step limit runs out the script falls back to an answer from observations.

It needs Qdrant (`docker compose up -d qdrant`), the embedding model on first run and LLM credentials in `.env`.

## Risks and limits

Each step sends the question, tool descriptions and full history to the LLM, so five steps can cost several times more than one RAG call. Watch for loops, wrong tools or arguments, and tools with side effects. Observations are untrusted data: a document or web page can contain instructions, so tools should be narrow, read-only where possible, and never grant broad access to shell, payments or writes. A fixed pipeline with routers is cheaper, faster and more predictable for repeatable workflows; use an agent when the set or order of tools is genuinely unknown in advance.

## Source files

- [agentic_rag.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/meta_architectures/agentic_rag.py)
- [src/meta_architectures/agentic_rag.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/meta_architectures/agentic_rag.py)
- [common.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/meta_architectures/common.py)

## Where to go next

Read how the model checks and regenerates its own answer in [Self-RAG](../self-rag/).
