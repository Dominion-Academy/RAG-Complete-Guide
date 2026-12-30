---
title: "Iterative RAG: итеративное уточнение запроса"
description: "Как Iterative RAG проверяет достаточность контекста, формирует следующий запрос и добирает документы до трёх итераций."
---

Некоторым вопросам нужны факты из нескольких документов. Один проход поиска может найти лишь часть. Iterative RAG продолжает искать: после каждого поиска он проверяет, достаточно ли собранного контекста, и, если нет, просит модель сформировать следующий запрос.

## Как работает цикл

`IterativeRAG` из `src/meta_architectures/iterative_rag.py` выполняет до `max_iterations=3` итераций:

1. Находит документы по текущему запросу.
2. Добавляет новые документы в накопленный контекст, пропуская дубликаты.
3. Просит LLM вернуть JSON с полями `sufficient` (логическое значение) и `next_query` (строка или `null`).
4. Останавливается, если контекста достаточно, следующего запроса нет или этот запрос уже пробовали. Иначе продолжает с новым запросом.

Каждый `IterationStep` хранит запрос, документы и вердикт `sufficient`. Итоговый ответ генерируется по накопленному контексту.

## Запуск демо

```bash
uv run python -m src.modules.meta_architectures.iterative_rag
```

Демо печатает по строке на итерацию: запрос, число документов, исходные файлы и значение `sufficient`, затем итоговый ответ. Нужны Qdrant (`docker compose up -d qdrant`), модель эмбеддингов при первом запуске и учётные данные LLM в `.env`.

## Исходники

- [iterative_rag.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/meta_architectures/iterative_rag.py)
- [src/meta_architectures/iterative_rag.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/meta_architectures/iterative_rag.py)
- [common.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/meta_architectures/common.py)

## Куда идти дальше

Посмотрите, как модель выбирает инструменты для задачи, в статье [Agentic RAG](../agentic-rag/).
