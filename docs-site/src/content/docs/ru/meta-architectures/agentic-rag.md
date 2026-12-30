---
title: "Agentic RAG: агент с инструментами"
description: "Как Agentic RAG выбирает инструменты вроде поиска по документам и калькулятора, наблюдает результаты и формирует ответ."
---

Agentic RAG даёт модели набор инструментов и позволяет решать, какой инструмент вызвать следующим. Вместо фиксированной последовательности «найти и ответить» модель планирует шаги, видит результаты инструментов и продолжает, пока не сможет завершить ответ.

## Как это устроено

`AgenticRAG` из `src/meta_architectures/agentic_rag.py` делает до `max_steps=5` шагов. Модель получает описание доступных инструментов и возвращает JSON одного из двух видов:

- `{"action": "tool", "tool": "имя_инструмента", "input": "..."}` — вызвать инструмент;
- `{"action": "finish", "answer": "..."}` — вернуть итоговый ответ.

В демо определены два инструмента:

- `search_docs`: ищет в базе знаний службы поддержки через retriever (`top_k=2`) и возвращает отформатированные выдержки до 2000 символов.
- `calculator`: вычисляет арифметическое выражение и возвращает результат строкой.

После каждого вызова наблюдение добавляется в диалог, поэтому следующий шаг модели видит результат. Когда лимит шагов исчерпан, финальный промпт просит модель ответить по всему собранному.

## Запуск демо

```bash
uv run python -m src.modules.meta_architectures.agentic_rag
```

Скрипт печатает каждый шаг в виде `action(name=..., input=...) -> observation`, затем итоговый ответ. Нужны Qdrant (`docker compose up -d qdrant`), модель эмбеддингов при первом запуске и учётные данные LLM в `.env`. Калькулятор выполняет выражение, возвращённое моделью, через Python `eval`; для локального демо это допустимо, но не выставляйте такой инструмент в продакшене.

## Исходники

- [agentic_rag.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/meta_architectures/agentic_rag.py)
- [src/meta_architectures/agentic_rag.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/meta_architectures/agentic_rag.py)
- [common.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/meta_architectures/common.py)

## Куда идти дальше

Прочитайте, как модель проверяет и перегенерирует собственный ответ, в статье [Self-RAG](../self-rag/).
