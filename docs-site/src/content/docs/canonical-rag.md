---
title: "Canonical RAG pipeline in Python: chunks, Qdrant and prompts"
description: "Walk through the full RAG pipeline: split documents into chunks, embed them, store vectors in Qdrant, retrieve context, build prompts and generate an answer."
---

This page connects the pieces into a full RAG pipeline. It loads texts from the dataset, splits them into chunks, embeds the chunks, stores them in Qdrant, retrieves the three closest chunks for a question and passes them to an LLM.

## How the pipeline works

```mermaid
flowchart LR
  D["Documents"] --> S["split_by_words"]
  S --> E["FastEmbed"]
  E --> Q["Qdrant collection"]
  U["Question"] --> R["SimpleRetriever"]
  Q --> R
  R --> P["Prompt context"]
  P --> L["LLM"]
  L --> A["Answer"]
```

1. `load.py` reads the first 100 texts from `falcon_refined_web/data.csv`, splits each text with `split_by_words` (default 100 words) and turns the chunks into `Document` objects with `doc_id` and chunk number metadata.
2. `QdrantCollectionKnowledgeStorage` embeds the chunks with `FastEmbedEmbeddingsModel` and stores them in the collection `canonical_rag_documents`.
3. `run.py` connects to the same collection, retrieves `TOP_K = 3` chunks for the question "What is the Berry Export Summary 2028 and what is its purpose?" and builds the system and user prompts.
4. The model receives the question and the retrieved context and answers in English.

A passage around 100 words keeps the context focused. The answer is often contained in one or two sentences, while whole documents add unrelated text and multiply the tokens sent to the model. Sending three retrieved chunks instead of whole documents keeps the prompt at a few hundred tokens instead of several thousand. The trade-off is clear: smaller passages retrieve better, but too small a chunk can lose the surrounding context.

## How the prompt is built

Both prompts are `string.Template` objects in `run.py`:

```python
SYSTEM_PROMPT = Template(
    "You are a useful assistant. Use the language specified in $lang for your entire response. "
    "Answer the user's question briefly using only contextual data."
)
USER_PROMPT = Template("Question: $query\n\nContext (the ONLY source of truth):\n$context")
```

The model is told that the context is the only source of truth, the answer must be brief and the response language is set explicitly. The repository also keeps longer ready-to-use templates in `src/components/prompts.py`, in Russian and English. They add three groups of rules:

- **Clear instructions.** Answer only from the context; if the context is missing facts, say so; do not use internal knowledge that is not in the context.
- **Citations.** Attach each claim to a source, for example `[Source: Document Name, Page or Slide Number]` or `[Источник: Название документа, страница]`. Citations make the answer verifiable and add output tokens.
- **Response format.** Put the direct answer first, then details and sources; answer multi-part questions point by point; use the language of the question.

A related prompt pattern adds a confidence level after the answer: `HIGH`, `MEDIUM`, `LOW` or `NO CONFIDENCE` with a short explanation.

Domain rules modify the prompt further. Technical documentation must keep all steps, prerequisites, warnings and source terminology; legal answers quote the source text and separate quotes from interpretation; support answers acknowledge the problem, give practical steps and name the next actions when the context lacks a full solution. These rules target three kinds of hallucination in RAG: factual claims missing from the documents, a plausible answer invented when retrieval returns nothing useful, and a broken answer structure.

## Run the pipeline

Prepare the dataset and start Qdrant:

```bash
uv run python -m src.datasets.falcon_refined_web.load_dataset
docker compose up -d qdrant
```

Load the documents into Qdrant:

```bash
uv run python -m src.modules.vector_search.canonical_rag.load
```

The script prints `Готово` when all chunks are stored. Now run the query:

```bash
uv run python -m src.modules.vector_search.canonical_rag.run
```

The run needs `LLM_BASE_URL`, `LLM_MODEL` and `LLM_API_KEY` in `.env` and a running Qdrant on `localhost:6333`. It prints the retrieved chunks, then `Answer:` with the model response and token counts. The expected answer in the module readme is a short summary of the Berry Export Summary 2028; exact wording depends on the model.

## Source files

- [load.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/vector_search/canonical_rag/load.py)
- [run.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/vector_search/canonical_rag/run.py)
- [readme.md](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/vector_search/canonical_rag/readme.md)
- [src/components/knowledge_storage.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/components/knowledge_storage.py)
- [src/components/text_splitters.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/components/text_splitters.py)
- [src/components/embeddings.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/components/embeddings.py)
- [src/components/llm.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/components/llm.py)
- [src/components/prompts.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/components/prompts.py)

## Where to go next

The basic pipeline always retrieves the top chunks for the original query. A further improvement is [query rewriting and transformation](../pre-retrieval/) before retrieval.
