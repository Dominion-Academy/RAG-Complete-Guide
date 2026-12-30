---
title: "Query rewriting for RAG: Multi Query, Step Back and HyDE"
description: "Learn three query transformation techniques for RAG, Multi Query Rewriting, Step Back Prompting and HyDE, and run their examples on a sample query."
---

A user question is not always a good search query. It may be too short, use different words from the documents, or ask about a detail while the answer requires general context. Query transformation rewrites the question before retrieval. The examples in this section use an LLM for rewriting and print the transformed queries.

## Three techniques

- **Multi Query Rewriting.** The model produces 3–5 rephrasings of the same question using different words and aspects. Each variant is searched separately, so recall grows. `MultiQueryRewriter` in `src/components/pre_retrieval.py` returns a JSON list of queries; the demo prints them one per line.
- **Step Back Prompting.** The model replaces a specific question with a broader question about the underlying principle. Searching the broader question finds background material that the narrow query misses. `StepBackPromptingRewriter` returns a single abstract query.
- **HyDE (Hypothetical Document Embeddings).** The model writes a hypothetical passage that would answer the question. In a full pipeline this passage is embedded instead of the question, because a detailed passage is closer to real documents in vector space. `HyDERewriter` returns the generated passage; the demo prints it.

All three demos use the query "What is the Berry Export Summary 2028 and what is its purpose?" and need `LLM_BASE_URL`, `LLM_MODEL` and `LLM_API_KEY` in `.env`.

## Run the examples

```bash
uv run python -m src.modules.vector_search.pre_retrieval.multi_query_rewriting
uv run python -m src.modules.vector_search.pre_retrieval.step_back_prompting
uv run python -m src.modules.vector_search.pre_retrieval.hyde
```

The first command prints several alternative queries, the second prints one broader question, and the third prints a generated passage. No vector database or Docker service is needed.

## Source files

- [multi_query_rewriting.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/vector_search/pre_retrieval/multi_query_rewriting.py)
- [step_back_prompting.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/vector_search/pre_retrieval/step_back_prompting.py)
- [hyde.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/vector_search/pre_retrieval/hyde.py)
- [src/components/pre_retrieval.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/components/pre_retrieval.py)
- [src/components/llm.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/components/llm.py)

## Where to go next

With better queries in hand, see how lexical and semantic retrieval work in [Retrieval](../retrieval/).
