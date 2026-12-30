---
title: "Подготовка запроса для RAG: Multi Query, Step Back и HyDE"
description: "Три техники преобразования запроса для RAG (Multi Query Rewriting, Step Back Prompting и HyDE), декомпозиция вопроса и запуск их примеров."
---

Вопрос пользователя не всегда хорош для поиска. Он бывает слишком коротким, использует другие слова, чем документы, или спрашивает о детали, когда для ответа нужен общий контекст. Преобразование запроса переписывает вопрос до поиска. Примеры в этом разделе используют LLM для переписывания и печатают полученные запросы.

## Три техники

- **Multi Query Rewriting.** Модель делает 3–5 переформулировок одного вопроса разными словами и с разных сторон. Каждый вариант ищется отдельно, поэтому растёт полнота поиска. `MultiQueryRewriter` из `src/components/pre_retrieval.py` возвращает JSON-список запросов; демо печатает их построчно.
- **Step Back Prompting.** Модель заменяет конкретный вопрос более общим вопросом о базовом принципе. Поиск по общему вопросу находит справочный материал, который узкий запрос пропускает. `StepBackPromptingRewriter` возвращает один абстрактный запрос.
- **HyDE (Hypothetical Document Embeddings).** Модель пишет гипотетический фрагмент, который ответил бы на вопрос. В полном пайплайне вместо вектора вопроса в индекс уходит вектор этого подробного текста: он ближе к реальным документам в пространстве эмбеддингов. `HyDERewriter` возвращает сгенерированный фрагмент; демо печатает его.

Все три демо используют запрос "What is the Berry Export Summary 2028 and what is its purpose?" и требуют `LLM_BASE_URL`, `LLM_MODEL` и `LLM_API_KEY` в `.env`.

## Декомпозиция запроса

Составной вопрос вроде «сравни телефон A и телефон B по цене, камере и отзывам» плохо решается перефразированием: в нём несколько информационных потребностей. Декомпозиция (query decomposition) делит его на простые подзапросы: «характеристики телефона A», «цена телефона A», «отзывы о телефоне A» и такие же для B. Каждый подзапрос ищется отдельно, а найденные чанки объединяются перед генерацией.

Если добавить в подзапрос слова предметной области («цена», «характеристики», «отзывы»), поиск захватит разные полезные куски. Декомпозиция — ещё один вызов LLM: он тратит токены и добавляет задержку, а простым вопросам не нужен. В репозитории три переписывателя реализованы отдельными компонентами; декомпозицию можно собрать так же, но объединение нескольких переписываний в один промпт усложняет тестирование.

## Что ещё делают с запросом

- **Маршрутизация.** До поиска спросить LLM, нужна ли вообще база знаний; этот приём используется в [Adaptive RAG](../meta-architectures/adaptive-rag/).
- **Извлечение фильтров метаданных.** Описать в промпте допустимые поля и значения и попросить модель вернуть только фильтры, явно названные в вопросе; см. [Метаданные и фильтрация](../metadata/).
- **Комбинирование техник.** Multi Query, Step Back и HyDE могут работать в одном пайплайне, но каждый лишний вызов стоит токенов; проверяйте изменения по одному.

## Запуск

```bash
uv run python -m src.modules.vector_search.pre_retrieval.multi_query_rewriting
uv run python -m src.modules.vector_search.pre_retrieval.step_back_prompting
uv run python -m src.modules.vector_search.pre_retrieval.hyde
```

Первая команда печатает несколько альтернативных запросов, вторая — один более общий вопрос, третья — сгенерированный фрагмент. Векторная база и Docker не нужны. Переписыватель, которому нужен JSON, прогоняет ответ LLM через `repair_json_string` перед разбором: модель может добавить лишний текст или сломать форматирование.

## Исходники

- [multi_query_rewriting.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/vector_search/pre_retrieval/multi_query_rewriting.py)
- [step_back_prompting.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/vector_search/pre_retrieval/step_back_prompting.py)
- [hyde.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/vector_search/pre_retrieval/hyde.py)
- [src/components/pre_retrieval.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/components/pre_retrieval.py)
- [src/components/llm.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/components/llm.py)

## Куда идти дальше

С улучшенными запросами разберите, как работают лексический и семантический поиск: [поиск](../retrieval/).
