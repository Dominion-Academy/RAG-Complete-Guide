---
title: "RAGAS: метрики и эксперименты оценки RAG на Python"
description: "Запуск скриптов RAGAS из репозитория: локальный CSV-датасет, Context Precision, своя метрика и сравнение экспериментов с разным top_k."
---

RAGAS считает метрики RAG с помощью LLM-судьи и организует их как эксперименты: датасет, проверяемый пайплайн и метрики. Эксперимент прогоняет пайплайн по каждой записи датасета, оценивает ответы и сохраняет результаты. Скрипты в `src/modules/evaluation/ragas_evals/` показывают рабочий процесс на общем пайплайне оценки из [обзора](../).

## Рабочий процесс и скрипты

- `create_dataset.py` создаёт локальный CSV-датасет `first_eval_dataset` с двумя парами «вопрос — эталон».
- `estimate_context_precision.py` находит top-5 документов и печатает `Context Precision Score: ...` метрикой `ContextPrecision`.
- `estimate_custom.py` определяет свою метрику `greeting_checking` со значениями `pass` и `fail`; она просто проверяет наличие `Hello` в ответе, поэтому LLM-судья здесь не нужен.
- `first_experiment.py` запускает пайплайн с `top_k=1` и `top_k=3` и сохраняет ответы в файлах экспериментов.

RAGAS делит метрики на LLM-зависимые и детерминированные, а по результату — на дискретные, числовые и ранжирующие. Генерация синтетических вопросов строит запросы по чанкам документов по двум осям: одношаговое или многошаговое рассуждение и конкретная или абстрактная формулировка. Эта возможность описана в документации RAGAS; запускаемые скрипты репозитория сосредоточены на датасете, метриках и эксперименте.

## Запуск скриптов

Запускайте из корня репозитория: сначала создаётся датасет, затем остальные шаги. Общему пайплайну нужны Qdrant и учётные данные в `.env` (см. [обзор](../)):

```bash
uv run python -m src.modules.evaluation.ragas_evals.create_dataset
uv run python -m src.modules.evaluation.ragas_evals.estimate_context_precision
uv run python -m src.modules.evaluation.ragas_evals.estimate_custom
uv run python -m src.modules.evaluation.ragas_evals.first_experiment
```

В проекте зафиксированы совместимые версии: `ragas==0.3.9` и `langchain-community<0.4`. Не обновляйте их вручную без проверки совместимости, об этом предупреждает `ragas_evals/readme.md`. RAGAS тянет много зависимостей и используется только в скриптах оценки, а не в основном приложении; его метрики с LLM-судьёй лучше работают на моделях с поддержкой tool calling.

## Исходники

- [create_dataset.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/evaluation/ragas_evals/create_dataset.py)
- [estimate_context_precision.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/evaluation/ragas_evals/estimate_context_precision.py)
- [estimate_custom.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/evaluation/ragas_evals/estimate_custom.py)
- [first_experiment.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/evaluation/ragas_evals/first_experiment.py)
- [ragas_evals/readme.md](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/evaluation/ragas_evals/readme.md)
- [src/modules/evaluation/rag_pipelines/simple.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/evaluation/rag_pipelines/simple.py)

## Куда идти дальше

Дальше — [DeepEval](../deepeval/): тесты в стиле pytest и метрики RAG-триады. Или вернитесь к [обзору оценки](../).
