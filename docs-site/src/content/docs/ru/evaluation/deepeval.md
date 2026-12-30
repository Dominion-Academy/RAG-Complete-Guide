---
title: "DeepEval: RAG-тесты, golden- и synthetic-датасеты в Python"
description: "Запуск тестов и оценки DeepEval из репозитория: GEval, метрики контекста и ответа, golden-датасет и генерация synthetic-вопросов."
---

DeepEval запускает тесты и оценки по метрикам. В качестве LLM-судьи используется `LocalModel` поверх того же OpenAI-совместимого endpoint; метрики возвращают оценку от 0 до 1, порог прохождения по умолчанию — 0.5. Скрипты лежат в `src/modules/evaluation/deepeval_evals/` и используют общий пайплайн оценки службы поддержки из [обзора](../).

## Тесты и метрики RAG

- `test_first.py` проверяет корректность через `GEval` и `assert_test`. `LocalModel` оборачивает OpenAI-совместимый endpoint; `GEval` возвращает оценку от 0 до 1, порог прохождения по умолчанию — 0.5. Запуск: `uv run deepeval test run src/modules/evaluation/deepeval_evals/test_first.py`.
- `rag_evaluation.py` оценивает answer relevancy, faithfulness, contextual relevancy, contextual recall и contextual precision на двух записях службы поддержки. Вызов `evaluate` идёт с `AsyncConfig(max_concurrent=1, run_async=False)`, чтобы провайдер не отклонял одновременные запросы.
- `create_golden_dataset.py` превращает `src/datasets/ai_helpdesk/evaluation.csv` в `./dataset/golden_dataset.json` с полями вопроса и эталонного ответа.
- `evaluate_golden_dataset.py` собирает тест-кейсы из golden-датасета и оценивает первые пять вопросов метриками RAG-триады: answer relevancy, faithfulness и contextual relevancy.
- `generate_golden_dataset.py` собирает synthetic-датасет из исходных файлов через `Synthesizer`, адаптер эмбеддингов на FastEmbed с моделью `nomic-ai/nomic-embed-text-v1.5-Q` и модель-критика, затем пишет `./dataset/generated_golden_dataset.json`. Генерация в синхронном режиме идёт долго.

## Запуск скриптов

Python-модули запускаются как `uv run python -m src.modules.evaluation.deepeval_evals.<модуль>`. Сгенерированные датасеты лежат в локальной папке `dataset/`; скриптам нужны ключ LLM и запущенный Qdrant.

```bash
uv run deepeval test run src/modules/evaluation/deepeval_evals/test_first.py
uv run python -m src.modules.evaluation.deepeval_evals.rag_evaluation
uv run python -m src.modules.evaluation.deepeval_evals.create_golden_dataset
uv run python -m src.modules.evaluation.deepeval_evals.evaluate_golden_dataset
uv run python -m src.modules.evaluation.deepeval_evals.generate_golden_dataset
```

## Исходники

- [test_first.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/evaluation/deepeval_evals/test_first.py)
- [rag_evaluation.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/evaluation/deepeval_evals/rag_evaluation.py)
- [create_golden_dataset.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/evaluation/deepeval_evals/create_golden_dataset.py)
- [evaluate_golden_dataset.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/evaluation/deepeval_evals/evaluate_golden_dataset.py)
- [generate_golden_dataset.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/evaluation/deepeval_evals/generate_golden_dataset.py)

## Куда идти дальше

Дальше — [MLflow](../mlflow/) с запусками оценки в интерфейсе. Или вернитесь к [обзору оценки](../).
