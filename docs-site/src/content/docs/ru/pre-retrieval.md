---
title: "Подготовка запроса для RAG: Multi Query, Step Back и HyDE"
description: "Три техники преобразования запроса для RAG: Multi Query Rewriting, Step Back Prompting и HyDE, и запуск их примеров на одном вопросе."
---

Вопрос пользователя не всегда хорош для поиска. Он бывает слишком коротким, использует другие слова, чем документы, или спрашивает о детали, когда для ответа нужен общий контекст. Преобразование запроса переписывает вопрос до поиска. Примеры в этом разделе используют LLM для переписывания и печатают полученные запросы.

## Три техники

- **Multi Query Rewriting.** Модель делает 3–5 переформулировок одного вопроса разными словами и с разных сторон. Каждый вариант ищется отдельно, поэтому растёт полнота поиска. `MultiQueryRewriter` из `src/components/pre_retrieval.py` возвращает JSON-список запросов; демо печатает их построчно.
- **Step Back Prompting.** Модель заменяет конкретный вопрос более общим вопросом о базовом принципе. Поиск по общему вопросу находит справочный материал, который узкий запрос пропускает. `StepBackPromptingRewriter` возвращает один абстрактный запрос.
- **HyDE (Hypothetical Document Embeddings).** Модель пишет гипотетический фрагмент, который ответил бы на вопрос. В полном пайплайне в вектор ищется именно этот фрагмент, потому что подробный текст ближе к реальным документам в пространстве эмбеддингов. `HyDERewriter` возвращает сгенерированный фрагмент; демо печатает его.

Все три демо используют запрос "What is the Berry Export Summary 2028 and what is its purpose?" и требуют `LLM_BASE_URL`, `LLM_MODEL` и `LLM_API_KEY` в `.env`.

## Запуск

```bash
uv run python -m src.modules.vector_search.pre_retrieval.multi_query_rewriting
uv run python -m src.modules.vector_search.pre_retrieval.step_back_prompting
uv run python -m src.modules.vector_search.pre_retrieval.hyde
```

Первая команда печатает несколько альтернативных запросов, вторая — один более общий вопрос, третья — сгенерированный фрагмент. Векторная база и Docker не нужны.

## Исходники

- [multi_query_rewriting.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/vector_search/pre_retrieval/multi_query_rewriting.py)
- [step_back_prompting.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/vector_search/pre_retrieval/step_back_prompting.py)
- [hyde.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/vector_search/pre_retrieval/hyde.py)
- [src/components/pre_retrieval.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/components/pre_retrieval.py)
- [src/components/llm.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/components/llm.py)

## Куда идти дальше

С улучшенными запросами разберите, как работают лексический и семантический поиск: [поиск](../retrieval/).
