---
title: "RAGAS: RAG evaluation metrics and experiments in Python"
description: "Run RAGAS evaluation scripts from the repository: build a local CSV dataset, measure context precision, define a custom metric and compare top_k experiments."
---

RAGAS computes RAG metrics with an LLM judge and organises them as experiments: a dataset, the pipeline under test and metrics. Each experiment runs the pipeline on every dataset row, scores the outputs and saves the results. The scripts in `src/modules/evaluation/ragas_evals/` show the workflow on the shared helpdesk pipeline from [Evaluation](../).

## Workflow and scripts

- `create_dataset.py` creates a local CSV dataset `first_eval_dataset` with two question and reference pairs.
- `estimate_context_precision.py` retrieves the top 5 documents and prints `Context Precision Score: ...` using the `ContextPrecision` metric.
- `estimate_custom.py` defines a custom `greeting_checking` metric with values `pass` and `fail`; it simply checks whether `Hello` is in the response, so this metric needs no LLM judge.
- `first_experiment.py` runs the pipeline with `top_k=1` and `top_k=3` and saves the responses in experiment files.

RAGAS also classifies metrics into LLM-based and deterministic ones, and into discrete, numeric and ranking results. Its synthetic question generation builds questions from document chunks along two axes: single-step or multi-step reasoning, and concrete or abstract wording. That feature is described in the RAGAS docs; the runnable scripts in this repository focus on the dataset, metric and experiment flow.

## Run the scripts

Run them from the repository root after creating the dataset; the shared pipeline needs Qdrant and `.env` credentials (see [Evaluation](../)):

```bash
uv run python -m src.modules.evaluation.ragas_evals.create_dataset
uv run python -m src.modules.evaluation.ragas_evals.estimate_context_precision
uv run python -m src.modules.evaluation.ragas_evals.estimate_custom
uv run python -m src.modules.evaluation.ragas_evals.first_experiment
```

The project pins compatible versions: `ragas==0.3.9` and `langchain-community<0.4`. Do not upgrade them by hand without checking compatibility, as noted in `ragas_evals/readme.md`. RAGAS pulls many dependencies and is used only in these evaluation scripts, not in the main application; its LLM-based metrics work better with models that support tool calling.

## Source files

- [create_dataset.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/evaluation/ragas_evals/create_dataset.py)
- [estimate_context_precision.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/evaluation/ragas_evals/estimate_context_precision.py)
- [estimate_custom.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/evaluation/ragas_evals/estimate_custom.py)
- [first_experiment.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/evaluation/ragas_evals/first_experiment.py)
- [ragas_evals/readme.md](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/evaluation/ragas_evals/readme.md)
- [src/modules/evaluation/rag_pipelines/simple.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/evaluation/rag_pipelines/simple.py)

## Where to go next

Continue with [DeepEval](../deepeval/) for pytest-style tests and RAG triad metrics, or go back to the [evaluation overview](../).
