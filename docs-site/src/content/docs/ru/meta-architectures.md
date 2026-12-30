---
title: "Мета-архитектуры RAG: когда обычного RAG недостаточно"
description: "Сравниваем адаптивный, корректирующий, итеративный, агентный и самопроверяющий RAG, а также случай, когда хватает всего контекста."
---

Базовый RAG один раз находит чанки и один раз генерирует ответ. Этого не хватает, когда поиск не нужен, когда найденные документы нерелевантны, когда контекста мало или когда вопрос требует нескольких шагов и инструментов. Мета-архитектуры добавляют вокруг поиска решение или цикл.

Все примеры раздела используют одни и те же документы службы поддержки из `src/datasets/ai_helpdesk/data/`. Большинство вызывает `create_helpdesk_retriever()` из `src/modules/meta_architectures/common.py`: он пересоздаёт коллекцию Qdrant `meta_architectures_helpdesk` с мультиязычной моделью эмбеддингов `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2` и режет документы на чанки до 1200 символов. Для этих примеров запустите Qdrant (`docker compose up -d qdrant`) и укажите `LLM_BASE_URL`, `LLM_MODEL` и `LLM_API_KEY` в `.env`.

## Сравнение

| Подход | Что добавляет | Когда использовать |
|---|---|---|
| All Data in Context | Поиска нет: весь корпус кладётся в промпт | Документы помещаются в окно контекста и редко меняются |
| Adaptive RAG | Маршрутизатор выбирает между прямым ответом и векторным поиском | Многие простые вопросы не требуют поиска |
| Corrective RAG | Оценивает найденные документы и переписывает запрос при неудачном поиске | Качество поиска нестабильно, запросы часто плохие |
| Iterative RAG | Проверяет достаточность контекста и добирает документы | Вопросы на несколько шагов требуют фактов из разных документов |
| Agentic RAG | Даёт модели инструменты и наблюдение за результатами | Нужны поиск и вычисления или другие действия |
| Self-RAG | Модель критикует свой ответ и перегенерирует его при провале проверки | Ответы должны опираться на найденные документы |

## All Data in Context

`all_data_in_context.py` читает файлы службы поддержки и печатает их количество и общий размер. Затем `AllDataInContextRAG` отправляет все документы в промпт и печатает ответ с числом входных токенов. После этого `CompressedContextRAG` через `FastEmbedReranker` отбирает только документы, помещающиеся в `max_chars=8000`, и генерирует ответ по сокращённому контексту. Скрипт показывает цену отправки всего корпуса и один способ её снизить. Нужен ключ LLM, сервис Qdrant не требуется.

## Запуск примеров

```bash
uv run python -m src.modules.meta_architectures.all_data_in_context
uv run python -m src.modules.meta_architectures.adaptive_rag
uv run python -m src.modules.meta_architectures.corrective_rag
uv run python -m src.modules.meta_architectures.iterative_rag
uv run python -m src.modules.meta_architectures.agentic_rag
uv run python -m src.modules.meta_architectures.self_rag
```

При первом запуске скачиваются модели эмбеддингов и реранкера. Каждый скрипт печатает поля, описанные на его странице, и итоговый ответ; все они обращаются к LLM и поэтому требуют учётные данные в `.env`.

## Исходники

- [common.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/meta_architectures/common.py)
- [all_data_in_context.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/meta_architectures/all_data_in_context.py)
- [adaptive_rag.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/meta_architectures/adaptive_rag.py)
- [corrective_rag.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/meta_architectures/corrective_rag.py)
- [iterative_rag.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/meta_architectures/iterative_rag.py)
- [agentic_rag.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/meta_architectures/agentic_rag.py)
- [self_rag.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/meta_architectures/self_rag.py)

## Следующие страницы

- [Adaptive RAG](../meta-architectures/adaptive-rag/)
- [Corrective RAG](../meta-architectures/corrective-rag/)
- [Iterative RAG](../meta-architectures/iterative-rag/)
- [Agentic RAG](../meta-architectures/agentic-rag/)
- [Self-RAG](../meta-architectures/self-rag/)
