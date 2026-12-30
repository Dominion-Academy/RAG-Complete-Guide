---
title: "Adaptive RAG: адаптивная стратегия поиска"
description: "Как Adaptive RAG направляет вопрос в прямой ответ или векторный поиск, и запуск демо с маршрутизатором на двух вопросах."
---

Не каждому вопросу нужен поиск. Adaptive RAG ставит перед пайплайном маршрутизатор: небольшой вызов LLM классифицирует вопрос и выбирает маршрут до ответа.

## Маршруты

`QueryRouter` из `src/meta_architectures/adaptive_rag.py` выбирает между двумя маршрутами: `no_retrieval` и `vector_search`. Он возвращает JSON с полями `route` и `reason`. Если ответ не удалось разобрать или маршрут неизвестен, роутер выбирает `vector_search`.

- `no_retrieval`: модель отвечает напрямую, без поиска по документам. Этого достаточно для простых вопросов вроде «Сколько будет 2 + 2?».
- `vector_search`: `AdaptiveRAG` находит документы в коллекции службы поддержки, собирает контекст с ограничением `max_chars` и отвечает только по этому контексту.

## Запуск демо

```bash
uv run python -m src.modules.meta_architectures.adaptive_rag
```

Демо задаёт роутеру два вопроса и печатает для каждого `Маршрут`, `Причина`, число документов и ответ. Для простого арифметического вопроса вы должны увидеть `no_retrieval` и ноль документов; для вопроса про AI HelpDesk — `vector_search` и найденные документы. Нужны Qdrant (`docker compose up -d qdrant`) и учётные данные LLM в `.env`; при первом запуске также загружается модель эмбеддингов.

## Исходники

- [adaptive_rag.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/meta_architectures/adaptive_rag.py)
- [src/meta_architectures/adaptive_rag.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/meta_architectures/adaptive_rag.py)
- [common.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/meta_architectures/common.py)

## Куда идти дальше

Читайте о [Corrective RAG](../corrective-rag/), чтобы увидеть, что делать с неудачным поиском.
