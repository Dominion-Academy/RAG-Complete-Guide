---
title: "DeepEval: RAG tests, golden datasets and synthetic questions"
description: "Run DeepEval tests and RAG evaluations from the repository: GEval correctness, contextual and answer metrics, golden and synthetic datasets."
---

DeepEval runs metric-based tests and evaluations. It uses an LLM judge wrapped in `LocalModel` over the same OpenAI-compatible endpoint, and its metrics return a score from 0 to 1 with a default pass threshold of 0.5. The scripts live in `src/modules/evaluation/deepeval_evals/` and use the shared helpdesk pipeline from [Evaluation](../).

## Tests and RAG metrics

- `test_first.py` checks correctness with `GEval` and `assert_test`. A `LocalModel` wraps the OpenAI-compatible endpoint; `GEval` returns a score from 0 to 1 with a default pass threshold of 0.5. Run it with `uv run deepeval test run src/modules/evaluation/deepeval_evals/test_first.py`.
- `rag_evaluation.py` evaluates answer relevancy, faithfulness, contextual relevancy, contextual recall and contextual precision on two helpdesk records. It calls `evaluate` with `AsyncConfig(max_concurrent=1, run_async=False)` so the provider does not reject concurrent requests.
- `create_golden_dataset.py` converts `src/datasets/ai_helpdesk/evaluation.csv` into `./dataset/golden_dataset.json` with question and expected-answer fields.
- `evaluate_golden_dataset.py` builds test cases from the golden dataset and evaluates the first five golden questions with the RAG triad metrics: answer relevancy, faithfulness and contextual relevancy.
- `generate_golden_dataset.py` builds a synthetic dataset from the source files with `Synthesizer`, a FastEmbed embedding adapter using `nomic-ai/nomic-embed-text-v1.5-Q` and a critic model, then writes `./dataset/generated_golden_dataset.json`. Generation is slow in synchronous mode.

## Run the scripts

Run the Python modules with `uv run python -m src.modules.evaluation.deepeval_evals.<module>`. The generated datasets live in a local `dataset/` directory, and the scripts need an LLM key and a running Qdrant.

```bash
uv run deepeval test run src/modules/evaluation/deepeval_evals/test_first.py
uv run python -m src.modules.evaluation.deepeval_evals.rag_evaluation
uv run python -m src.modules.evaluation.deepeval_evals.create_golden_dataset
uv run python -m src.modules.evaluation.deepeval_evals.evaluate_golden_dataset
uv run python -m src.modules.evaluation.deepeval_evals.generate_golden_dataset
```

## Source files

- [test_first.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/evaluation/deepeval_evals/test_first.py)
- [rag_evaluation.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/evaluation/deepeval_evals/rag_evaluation.py)
- [create_golden_dataset.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/evaluation/deepeval_evals/create_golden_dataset.py)
- [evaluate_golden_dataset.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/evaluation/deepeval_evals/evaluate_golden_dataset.py)
- [generate_golden_dataset.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/evaluation/deepeval_evals/generate_golden_dataset.py)

## Where to go next

Continue with [MLflow](../mlflow/) for evaluation runs in a UI, or go back to the [evaluation overview](../).
