---
title: "MLflow для оценки RAG: датасеты, AI Gateway и свои скореры"
description: "Как вести оценку RAG в MLflow: golden-датасет, модель через AI Gateway, запуск скореров, свои LLM- и кодовые метрики и разбор ошибок."
---

Скрипты в `src/modules/evaluation/mlflow_experiments/` ведут оценку в MLflow-сервере по адресу `http://localhost:5000`. Запуск сервера: `docker compose up -d mlflow`; compose-сервис хранит состояние в SQLite внутри тома контейнера. MLflow держит модели-судьи и подключение к LLM в одном месте: модель, зарегистрированная в AI Gateway, вызывается из кода как `gateway:/my-model`, а её API-ключ и базовый URL остаются в интерфейсе MLflow.

## Рабочий процесс

- `create_dataset.py` читает `src/datasets/ai_helpdesk/evaluation.csv` (колонки `question`, `answer`, `headings`) и создаёт датасет `golden_dataset` в эксперименте `5`, сохраняя `inputs.question` и ожидания с эталонным ответом и релевантным заголовком.
- `run_experiment.py` оценивает пайплайн скорером `Correctness` с `top_k=6`, используя захардкоженные id датасета и эксперимента.
- `run_with_custom_metrics.py` добавляет двух скореров: LLM-судью `greeting check` на приветствие в начале ответа и кодовый скорер `used_relevant_heading`, который запускает поиск с `top_k=3` и проверяет, есть ли среди найденных заголовков `relevant_heading` из ожиданий датасета. Ещё он выставляет `MLFLOW_GENAI_EVAL_MAX_SCORER_WORKERS=1` и `MLFLOW_GENAI_EVAL_MAX_WORKERS=1` против ошибок `429` и делает паузу в одну секунду между вызовами.

В скриптах захардкожены id эксперимента (`5`), id датасета и имя модели `gateway:/my-model`; перед запуском подставьте значения своего MLflow-сервера, эксперимента и модели. Если колонка Response или метрика пустая, смотрите логи AI Gateway: не прошёл вызов модели.

## Запуск скриптов

```bash
docker compose up -d mlflow
uv run python -m src.modules.evaluation.mlflow_experiments.create_dataset
uv run python -m src.modules.evaluation.mlflow_experiments.run_experiment
uv run python -m src.modules.evaluation.mlflow_experiments.run_with_custom_metrics
```

## Исходники

- [create_dataset.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/evaluation/mlflow_experiments/create_dataset.py)
- [run_experiment.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/evaluation/mlflow_experiments/run_experiment.py)
- [run_with_custom_metrics.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/evaluation/mlflow_experiments/run_with_custom_metrics.py)
- [src/datasets/ai_helpdesk/evaluation.csv](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/datasets/ai_helpdesk/evaluation.csv)

## Куда идти дальше

Вернитесь к [обзору оценки](../), чтобы сравнить инструменты, или переходите к [Graph RAG](../../graph-rag/).
