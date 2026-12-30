---
title: "First RAG with n-grams: how retrieval works in Python"
description: "Build a minimal RAG retriever without embeddings: index character n-grams, score matches and evaluate retrieval with Hit Rate@k."
---

Before embeddings and vector databases, it helps to see retrieval at its simplest. This example builds a naive RAG system over a small news dataset using character n-grams: fixed-length pieces of text. It has no neural network and no vector database, yet it already follows the same pattern: retrieve context, put it into a prompt, generate an answer.

## How it works

The dataset `ru.txt` contains documents separated by blank lines. `NGramKnowledgeStorage` reads the file, assigns each document an id and builds an inverted index:

1. For every document, it extracts all character n-grams of length `n` (3 by default).
2. It records which document ids contain each n-gram.
3. For a query, `NGramRetriever` extracts the same n-grams, counts how many of them appear in each document and returns the top `k` documents with the highest overlap.

An n-gram here is a substring of `n` consecutive characters, so spaces and punctuation are included. For a text of length `L` there are `L - n + 1` windows; the code stores them in a set, so repeated n-grams count once. Words with a common root share n-grams: "кошка" and "кошки" both contain the trigrams "кош" and "ошк". The `score` of a retrieved document is the number of distinct n-grams from the query that occur in that document.

```mermaid
flowchart LR
  Q["Question"] --> R["NGramRetriever"]
  S["NGramKnowledgeStorage"] --> R
  R --> C["Top-k documents"]
  C --> P["Context in prompt"]
  Q --> P
  P --> L["LLM"]
  L --> A["Answer"]
```

The retrieved documents are joined into the prompt. The model receives the question and the context and answers in Russian, as requested by the system prompt in `app.py`.

## Run the example

```bash
uv run python -m src.modules.first_rag.app -n 3 -k 2 --query "Почему спасатели не могут приблизиться к семи молодым Ки-Лир, впавшим в кататонию в заброшенной шахте?"
```

The CLI prints the retrieved fragments with their `doc_id` and score, then the system and user prompts, then the answer and token counts. The expected answer is described in the module readme. The answer comes from the LLM, so small wording differences are normal. An LLM API key in `.env` is required.

## Evaluate retrieval

```bash
uv run python -m src.modules.first_rag.eval -n 3 -k 2
```

`eval.py` reads `evaluation.csv`, retrieves the top `k` documents for every question and checks whether the expected document id is among them. This metric is `Hit Rate@k`: the share of questions with at least one relevant document in the top `k`. It ranges from 0 to 1 and does not penalize extra irrelevant documents, so `k` is always stated next to the value. On the bundled dataset of 25 questions a run prints:

```text
===== FINAL RESULTS =====
N queries: 25
Hit Rate@2: 0.96
```

Evaluation uses only the local dataset and retriever, so it does not call the LLM. Documents with equal scores are ordered by the iteration order of a Python set, so another run can print `1.00`; resolving ties by `doc_id` gives a stable `0.96`. On Windows with a legacy cp1251 console the checkmark symbols may raise `UnicodeEncodeError`; set UTF-8 output for the run:

```powershell
$env:PYTHONIOENCODING='utf-8'
uv run python -m src.modules.first_rag.eval -n 3 -k 2
```

## Limitations

Character n-grams match by literal overlap and do not normalize case. They miss synonyms, word order and meaning: a question about "medicine" will not match a document that only says "treatment". The next step is to represent meaning with vectors: embeddings.

## Source files

- [src/modules/first_rag/app.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/first_rag/app.py)
- [src/modules/first_rag/eval.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/first_rag/eval.py)
- [src/modules/first_rag/readme.md](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/first_rag/readme.md)
- [src/datasets/qi_lir_news/ru.txt](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/datasets/qi_lir_news/ru.txt)
- [src/datasets/qi_lir_news/evaluation.csv](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/datasets/qi_lir_news/evaluation.csv)

## Where to go next

Go back to [Quickstart](../quickstart/) if you have not configured `.env` yet. Next, read [Embeddings](../embeddings/) to learn how text becomes vectors that capture meaning.
