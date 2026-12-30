---
title: "MLflow for RAG evaluation: AI Gateway and custom scorers"
description: "Log RAG evaluation runs to MLflow: create a golden dataset, connect a model through AI Gateway, run scorers and add custom LLM and code metrics."
---

The scripts in `src/modules/evaluation/mlflow_experiments/` log evaluation runs to an MLflow server at `http://localhost:5000`. Start it with `docker compose up -d mlflow`; the compose service stores its state in SQLite inside the container volume. MLflow keeps scorers and the LLM connection in one place: a model registered in AI Gateway is referenced from code as `gateway:/my-model`, while its API key and base URL stay in the MLflow UI.

## Workflow

- `create_dataset.py` reads `src/datasets/ai_helpdesk/evaluation.csv` (columns `question`, `answer`, `headings`) and creates the dataset `golden_dataset` in experiment `5`, storing `inputs.question` and expectations with the reference answer and relevant heading.
- `run_experiment.py` evaluates the pipeline with the `Correctness` scorer and `top_k=6`, using the hardcoded dataset id and experiment id.
- `run_with_custom_metrics.py` adds two scorers: an LLM judge `greeting check` for a greeting at the start of the answer, and a code scorer `used_relevant_heading` that runs retrieval with `top_k=3` and checks whether the retrieved headings include `relevant_heading` from the dataset expectations. It also sets `MLFLOW_GENAI_EVAL_MAX_SCORER_WORKERS=1` and `MLFLOW_GENAI_EVAL_MAX_WORKERS=1` to avoid `429` rate-limit errors and sleeps one second between calls.

The scripts use a hardcoded experiment id (`5`), a dataset id and the model name `gateway:/my-model`; adjust them to your own MLflow server, experiment and gateway model before running. If the Response column or a metric column is empty, check the AI Gateway logs: the model call failed.

## Run the scripts

```bash
docker compose up -d mlflow
uv run python -m src.modules.evaluation.mlflow_experiments.create_dataset
uv run python -m src.modules.evaluation.mlflow_experiments.run_experiment
uv run python -m src.modules.evaluation.mlflow_experiments.run_with_custom_metrics
```

## Source files

- [create_dataset.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/evaluation/mlflow_experiments/create_dataset.py)
- [run_experiment.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/evaluation/mlflow_experiments/run_experiment.py)
- [run_with_custom_metrics.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/evaluation/mlflow_experiments/run_with_custom_metrics.py)
- [src/datasets/ai_helpdesk/evaluation.csv](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/datasets/ai_helpdesk/evaluation.csv)

## Where to go next

Go back to the [evaluation overview](../) to compare the tools, or continue to [Graph RAG](../../graph-rag/).
