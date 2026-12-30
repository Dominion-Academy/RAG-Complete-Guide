---
title: "RAG evaluation: metrics, RAGAS, DeepEval and MLflow"
description: "Learn how to evaluate RAG systems: retrieval and generation metrics, golden and synthetic datasets, and hands-on examples with RAGAS, DeepEval and MLflow."
---

Answers from a RAG system can look convincing and still be wrong. Evaluation turns quality into numbers: did retrieval find the right chunks, and did the model use them faithfully? The repository evaluates a small helpdesk assistant over the documents in `src/datasets/ai_helpdesk/data/`.

## What to measure

- **Retrieval quality**: context precision and recall show whether the right chunks are in the retrieved list.
- **Generation quality**: faithfulness checks whether the answer is supported by the context; answer relevancy checks whether it answers the question.
- **Task-specific checks**: a custom metric can verify a simple rule, such as whether a greeting is present.
- **Datasets**: a golden dataset contains questions with reference answers; a synthetic dataset is generated from source documents to cover more cases.

## Shared evaluation pipeline

All evaluation tools import `pipeline` from `src/modules/evaluation/rag_pipelines/simple.py`. It splits the helpdesk markdown files into chunks with `recursive_split(max_chars=512, overlap=128)`, stores them in the Qdrant collection `simple_rag_eval` and generates answers with an LLM. The pipeline needs a running Qdrant (`docker compose up -d qdrant`), a FastEmbed model and the LLM variables in `.env`. In `simple.py` the `pipeline.load_data()` call in the `__main__` block is commented out; before the first evaluation, load the collection by calling it or by uncommenting the call and running the module once.

## RAGAS

RAGAS computes metrics with an LLM judge. The scripts in `src/modules/evaluation/ragas_evals/` show the workflow:

- `create_dataset.py` creates a local CSV dataset `first_eval_dataset` with two question and reference pairs.
- `estimate_context_precision.py` retrieves the top 5 documents and prints `Context Precision Score: ...`.
- `estimate_custom.py` defines a custom `greeting_checking` metric with values `pass` and `fail`.
- `first_experiment.py` runs the pipeline with `top_k=1` and `top_k=3` and stores experiment results.

Run them from the repository root after creating the dataset:

```bash
uv run python -m src.modules.evaluation.ragas_evals.create_dataset
uv run python -m src.modules.evaluation.ragas_evals.estimate_context_precision
uv run python -m src.modules.evaluation.ragas_evals.estimate_custom
uv run python -m src.modules.evaluation.ragas_evals.first_experiment
```

The project pins compatible versions: `ragas==0.3.9` and `langchain-community<0.4`. Do not upgrade them by hand without checking compatibility, as noted in `ragas_evals/readme.md`.

## DeepEval

DeepEval runs metric-based tests and evaluations:

- `test_first.py` checks correctness with `GEval` and `assert_test`; run it with `uv run deepeval test run src/modules/evaluation/deepeval_evals/test_first.py`.
- `rag_evaluation.py` evaluates answer relevancy, faithfulness, contextual relevancy, contextual recall and contextual precision on helpdesk records.
- `create_golden_dataset.py` converts `src/datasets/ai_helpdesk/evaluation.csv` into `./dataset/golden_dataset.json`.
- `evaluate_golden_dataset.py` evaluates the first five golden questions with the RAG triage metrics (answer relevancy, faithfulness, contextual relevancy).
- `generate_golden_dataset.py` builds a synthetic dataset from the source files with `Synthesizer` and a FastEmbed embedding adapter.

Run the Python modules with `uv run python -m src.modules.evaluation.deepeval_evals.<module>`. The generated dataset lives in a local `dataset/` directory, and the scripts need an LLM key and a running Qdrant.

## MLflow

The scripts in `src/modules/evaluation/mlflow_experiments/` track evaluation in an MLflow server at `http://localhost:5000`. Start it with `docker compose up -d mlflow`. `create_dataset.py` creates a `golden_dataset` from `evaluation.csv`, `run_experiment.py` evaluates the pipeline with the `Correctness` scorer, and `run_with_custom_metrics.py` adds a custom LLM judge for a greeting check. The scripts use a hardcoded experiment id (`5`), a dataset id and a gateway model name `gateway:/my-model`; adjust them to your own MLflow server and model before running.

## Source files

- [simple.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/evaluation/rag_pipelines/simple.py)
- [create_dataset.py (RAGAS)](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/evaluation/ragas_evals/create_dataset.py)
- [estimate_context_precision.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/evaluation/ragas_evals/estimate_context_precision.py)
- [estimate_custom.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/evaluation/ragas_evals/estimate_custom.py)
- [first_experiment.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/evaluation/ragas_evals/first_experiment.py)
- [test_first.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/evaluation/deepeval_evals/test_first.py)
- [rag_evaluation.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/evaluation/deepeval_evals/rag_evaluation.py)
- [create_golden_dataset.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/evaluation/deepeval_evals/create_golden_dataset.py)
- [evaluate_golden_dataset.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/evaluation/deepeval_evals/evaluate_golden_dataset.py)
- [generate_golden_dataset.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/evaluation/deepeval_evals/generate_golden_dataset.py)
- [create_dataset.py (MLflow)](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/evaluation/mlflow_experiments/create_dataset.py)
- [run_experiment.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/evaluation/mlflow_experiments/run_experiment.py)
- [run_with_custom_metrics.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/evaluation/mlflow_experiments/run_with_custom_metrics.py)
- [src/datasets/ai_helpdesk/evaluation.csv](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/datasets/ai_helpdesk/evaluation.csv)

## Where to go next

The next section covers knowledge graphs: [Graph RAG with Neo4j and Memgraph](../graph-rag/).
