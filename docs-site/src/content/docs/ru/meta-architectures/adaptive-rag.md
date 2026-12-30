---
title: "Adaptive RAG: маршрутизация запросов и прямой ответ"
description: "Как Adaptive RAG направляет вопрос в прямой ответ или векторный поиск, как роутер выбирает запасной маршрут и как запустить демо на двух вопросах."
---

Не каждому вопросу нужен поиск. Adaptive RAG ставит перед генерацией маршрутизатор (router): вызов LLM классифицирует вопрос и выбирает стратегию. На вопрос «Сколько будет 2 + 2?» можно ответить сразу, без документов, а вопрос об истории компании стоит отправить в поиск.

```mermaid
flowchart LR
  Q["Вопрос"] --> R{"QueryRouter"}
  R -- "no_retrieval" --> D["LLM отвечает напрямую"]
  R -- "vector_search" --> S["Найти top-k чанков"]
  S --> G["LLM отвечает по контексту"]
  D --> A["Ответ"]
  G --> A
```

## Маршруты и роутер

`QueryRouter` из `src/meta_architectures/adaptive_rag.py` выбирает между двумя маршрутами: `no_retrieval` и `vector_search`. Он возвращает JSON с полями `route` и `reason`:

```json
{"route": "vector_search", "reason": "Для ответа нужна база знаний AI HelpDesk."}
```

- `no_retrieval`: модель отвечает напрямую, без поиска по документам. Этого достаточно для приветствий, small talk и простых вопросов вроде «Сколько будет 2 + 2?».
- `vector_search`: `AdaptiveRAG` находит документы в коллекции службы поддержки, собирает контекст с ограничением `max_chars=8000` и отвечает только по этому контексту. Значения по умолчанию — `top_k=5` и `max_chars=8000`.

Если ответ не удалось разобрать или маршрут неизвестен, роутер выбирает `vector_search` и пишет причину запасного маршрута. Выбор осознанный: лишний поиск тратит токены и время, а ответ по памяти модели на вопрос о документах грозит ошибкой. Роутер тоже LLM и может ошибиться в обе стороны; перед использованием его проверяют на размеченном наборе вопросов. Чтобы добавить маршрут, расширьте `QueryRouter.ROUTES`, опишите его в промпте и обработайте в `AdaptiveRAG`.

## Запуск демо

```bash
uv run python -m src.modules.meta_architectures.adaptive_rag
```

Демо задаёт два вопроса и печатает для каждого `Маршрут`, `Причину`, число документов и ответ. Для простого арифметического вопроса вы увидите `no_retrieval` и ноль документов; для вопроса «Кто основал компанию и в каком году?» — `vector_search` и найденные документы. Нужны Qdrant (`docker compose up -d qdrant`) и учётные данные LLM в `.env`; при первом запуске также загружается модель эмбеддингов.

## Исходники

- [adaptive_rag.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/meta_architectures/adaptive_rag.py)
- [src/meta_architectures/adaptive_rag.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/meta_architectures/adaptive_rag.py)
- [common.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/meta_architectures/common.py)

## Куда идти дальше

Читайте о [Corrective RAG](../corrective-rag/), чтобы увидеть, что делать с неудачным поиском.
