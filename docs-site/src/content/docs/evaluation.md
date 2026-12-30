---
title: "RAG evaluation: metrics, RAGAS, DeepEval and MLflow"
description: "Learn how to evaluate RAG systems: retrieval and generation metrics, golden and synthetic datasets, and hands-on examples with RAGAS, DeepEval and MLflow."
---

Answers from a RAG system can look convincing and still be wrong. Evaluation turns quality into numbers: did retrieval find the right chunks, and did the model use them faithfully? The repository evaluates a small helpdesk assistant over the documents in `src/datasets/ai_helpdesk/data/`.

## What to measure

Metrics live on three levels, and improving a lower level does not guarantee a better upper one:

- **Component-level**: retrieval accuracy (are relevant chunks found?), reranking score (are the best chunks ranked first?).
- **End-to-end**: answer correctness against a reference answer, citation accuracy (does the model cite the sources it actually used?).
- **Business**: lagging indicators such as ticket deflection after a support bot is deployed. This guide covers the first two levels.

There is no single "quality score". Pick metrics for the decisions you need to make, for example whether a new embedding model or a slower reranker improves the system.

## LLM as a judge and the RAG triad

Automatic checks are fast but shallow: response length, latency, number of citations. Human review is deep but slow and expensive. An LLM judge sits in between: one model checks narrow properties of another model's answer. It can return a binary yes/no, a numeric score (1–5 or 0–10), compare two answers pairwise or compare an answer with a reference.

The RAG triad checks three properties:

1. **Context relevancy**: are the retrieved chunks relevant to the question?
2. **Faithfulness** (groundedness): is every claim in the answer supported by the context, without invented facts?
3. **Answer relevancy**: does the answer actually address the question?

Other useful metrics include answer correctness and answer similarity against a reference, factual accuracy over a question set, retrieval precision (share of retrieved chunks that are useful) and retrieval recall (share of all relevant chunks that were found). When you define a custom metric, measure one aspect, make the result easy to interpret, give the judge clear criteria and a few examples, and normalize values to a common range such as 0–1.

## Golden datasets and the evaluation process

A golden dataset contains questions with reference answers and, where relevant, the documents or chunks that should be found. Include different kinds of queries: basic facts, comparisons, troubleshooting, hypothetical situations and multi-step questions. A representative set of 200–500 examples is enough for many tasks; keep it in version control, track metric history between runs, check for duplicates and involve domain experts in labeling.

The evaluation loop is: run the system on the dataset, compute metrics, inspect questions where answers fail or hallucinate, locate the faulty stage (retrieval, prompt or model), change one thing and run again. Product rules and questions change, so the golden dataset stays alive.

```mermaid
flowchart LR
  D["Golden or synthetic dataset"] --> P["SimplePipeline: Qdrant and LLM"]
  P --> A["Answers and retrieved contexts"]
  A --> R["RAGAS metrics"]
  A --> E["DeepEval tests"]
  A --> M["MLflow evaluation"]
```

## Shared evaluation pipeline

All evaluation tools import `pipeline` from `src/modules/evaluation/rag_pipelines/simple.py`. It splits the helpdesk markdown files first by H1 headings, then into chunks with `recursive_split(max_chars=512, overlap=128)`, embeds them with `FastEmbedEmbeddingsModel(model_name="nomic-ai/nomic-embed-text-v1.5-Q")`, stores them in the Qdrant collection `simple_rag_eval` and generates answers with an LLM. The pipeline needs a running Qdrant (`docker compose up -d qdrant`), a FastEmbed model and the LLM variables in `.env`. In `simple.py` the `pipeline.load_data()` call in the `__main__` block is commented out; before the first evaluation, load the collection by calling it or by uncommenting the call and running the module once.

## Evaluation tools

Each tool has its own page with runnable scripts and setup details:

- [RAGAS](./ragas/): metrics with an LLM judge, local CSV datasets and experiments.
- [DeepEval](./deepeval/): pytest-style tests, `GEval`, RAG triad metrics and golden or synthetic datasets.
- [MLflow](./mlflow/): evaluation runs in the UI, AI Gateway models, custom LLM and code scorers.

## Source files

- [simple.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/evaluation/rag_pipelines/simple.py)
- [src/datasets/ai_helpdesk/evaluation.csv](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/datasets/ai_helpdesk/evaluation.csv)

## Where to go next

The next section covers knowledge graphs with Neo4j and Memgraph. Read [Graph RAG with Neo4j and Memgraph](../graph-rag/). For the retrieval pieces behind evaluation, see [Canonical RAG](../canonical-rag/).
