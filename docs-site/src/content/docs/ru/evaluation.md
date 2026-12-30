---
title: "Оценка качества RAG: метрики, RAGAS, DeepEval и MLflow"
description: "Как оценивать RAG: метрики поиска и генерации, golden и synthetic датасеты, практические примеры с RAGAS, DeepEval и MLflow."
---

Ответы RAG-системы могут звучать убедительно и при этом быть неверными. Оценка превращает качество в числа: нашёл ли поиск нужные чанки и опирается ли модель на них в ответе? В репозитории оценивается небольшой помощник службы поддержки по документам из `src/datasets/ai_helpdesk/data/`.

## Что измеряют

- **Качество поиска**: context precision и recall показывают, попали ли нужные чанки в список найденного.
- **Качество генерации**: faithfulness проверяет, подтверждается ли ответ контекстом; answer relevancy — отвечает ли он на вопрос.
- **Проверки под задачу**: пользовательская метрика может проверять простое правило, например наличие приветствия.
- **Датасеты**: golden-датасет содержит вопросы с эталонными ответами; synthetic-датасет генерируется по исходным документам, чтобы покрыть больше случаев.

## Общий пайплайн для оценки

Все инструменты импортируют `pipeline` из `src/modules/evaluation/rag_pipelines/simple.py`. Он режет markdown-файлы службы поддержки на чанки через `recursive_split(max_chars=512, overlap=128)`, складывает их в коллекцию Qdrant `simple_rag_eval` и генерирует ответы через LLM. Пайплайну нужны запущенный Qdrant (`docker compose up -d qdrant`), модель FastEmbed и переменные LLM в `.env`. В `simple.py` вызов `pipeline.load_data()` в блоке `__main__` закомментирован; перед первой оценкой загрузите коллекцию, вызвав его, или раскомментируйте вызов и один раз запустите модуль.

## RAGAS

RAGAS считает метрики с помощью LLM-судьи. Скрипты в `src/modules/evaluation/ragas_evals/` показывают рабочий процесс:

- `create_dataset.py` создаёт локальный CSV-датасет `first_eval_dataset` с двумя парами «вопрос — эталон».
- `estimate_context_precision.py` находит top-5 документов и печатает `Context Precision Score: ...`.
- `estimate_custom.py` определяет свою метрику `greeting_checking` со значениями `pass` и `fail`.
- `first_experiment.py` запускает пайплайн с `top_k=1` и `top_k=3` и сохраняет результаты экспериментов.

Запуск из корня репозитория после создания датасета:

```bash
uv run python -m src.modules.evaluation.ragas_evals.create_dataset
uv run python -m src.modules.evaluation.ragas_evals.estimate_context_precision
uv run python -m src.modules.evaluation.ragas_evals.estimate_custom
uv run python -m src.modules.evaluation.ragas_evals.first_experiment
```

В проекте зафиксированы совместимые версии: `ragas==0.3.9` и `langchain-community<0.4`. Не обновляйте их вручную без проверки совместимости, об этом предупреждает `ragas_evals/readme.md`.

## DeepEval

DeepEval запускает тесты и оценки по метрикам:

- `test_first.py` проверяет корректность через `GEval` и `assert_test`; запуск: `uv run deepeval test run src/modules/evaluation/deepeval_evals/test_first.py`.
- `rag_evaluation.py` оценивает answer relevancy, faithfulness, contextual relevancy, contextual recall и contextual precision на записях службы поддержки.
- `create_golden_dataset.py` превращает `src/datasets/ai_helpdesk/evaluation.csv` в `./dataset/golden_dataset.json`.
- `evaluate_golden_dataset.py` оценивает первые пять golden-вопросов метриками answer relevancy, faithfulness и contextual relevancy.
- `generate_golden_dataset.py` собирает synthetic-датасет из исходных файлов через `Synthesizer` и адаптер эмбеддингов на FastEmbed.

Python-модули запускаются как `uv run python -m src.modules.evaluation.deepeval_evals.<модуль>`. Сгенерированный датасет лежит в локальной папке `dataset/`; скриптам нужны ключ LLM и запущенный Qdrant.

## MLflow

Скрипты в `src/modules/evaluation/mlflow_experiments/` ведут оценку в MLflow-сервере по адресу `http://localhost:5000`. Запуск сервера: `docker compose up -d mlflow`. `create_dataset.py` создаёт `golden_dataset` из `evaluation.csv`, `run_experiment.py` оценивает пайплайн через `Correctness`-скорер, а `run_with_custom_metrics.py` добавляет собственную LLM-проверку приветствия. В скриптах захардкожены id эксперимента (`5`), id датасета и имя модели `gateway:/my-model`; перед запуском подставьте значения своего MLflow-сервера и модели.

## Исходники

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

## Куда идти дальше

Следующий раздел посвящён графам знаний: [Graph RAG с Neo4j и Memgraph](../graph-rag/).
