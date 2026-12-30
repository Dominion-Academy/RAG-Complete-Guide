---
title: "Self-RAG: самопроверка ответа"
description: "Как Self-RAG решает, нужен ли поиск, оценивает релевантность, опору на документы и полезность и перегенерирует ответ при провале проверки."
---

Self-RAG заставляет модель проверять собственную работу. До ответа она решает, нужен ли поиск; после генерации просит LLM оценить ответ по найденным документам и перегенерирует его, если проверка не прошла.

## Как это устроено

`SelfRAG` из `src/meta_architectures/self_rag.py` выполняет шаги:

1. **Решение о поиске.** LLM возвращает JSON с флагом `retrieve`. Для простых вопросов, где документы не нужны, модель отвечает напрямую без поиска.
2. **Поиск и ответ.** Retriever находит документы, собирает контекст, и модель генерирует ответ только по этому контексту.
3. **Критика.** LLM возвращает JSON с логическими полями: `relevant` (документы соответствуют вопросу), `supported` (ответ подтверждается документами) и `useful` (ответ полезен и понятен).
4. **Повтор при необходимости.** Если ответ не получил одновременно `relevant` и `supported`, модель получает критику как обратную связь и пробует снова, до `max_attempts=2`.

В объекте результата есть `need_retrieval`, `attempts`, три поля критики и текст ответа.

## Запуск демо

```bash
uv run python -m src.modules.meta_architectures.self_rag
```

Демо печатает `Нужен поиск`, `Попыток`, строку критики `Критика: relevant=..., supported=..., useful=...` и ответ. Нужны Qdrant (`docker compose up -d qdrant`), модель эмбеддингов при первом запуске и учётные данные LLM в `.env`. Скрипт есть в репозитории, хотя в исходной таблице README он не был указан.

## Исходники

- [self_rag.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/meta_architectures/self_rag.py)
- [src/meta_architectures/self_rag.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/meta_architectures/self_rag.py)
- [common.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/meta_architectures/common.py)

## Куда идти дальше

Вернитесь к [обзору мета-архитектур](../), чтобы сравнить подходы, или на [главную страницу гида](../../).
