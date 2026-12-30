---
title: "Метаданные в RAG: извлечение и фильтрация"
description: "Как извлечь фильтры метаданных из запроса пользователя с помощью LLM и как применить фильтры по payload в Qdrant."
---

Метаданные добавляют чанкам структуру: подразделение, уровень доступа, рейтинг, категорию. Фильтрация по payload сужает поиск до сравнения векторов и удерживает ответ в нужной части базы знаний.

## Два примера

**Извлечение фильтров из запроса.** `metadata_extraction.py` определяет `LLMMetadataExtractor`. Модель получает описание допустимых полей: `department` со значениями `research`, `engineering`, `marketing` и `rating` от 0 до 5. Она возвращает небольшой JSON с фильтрами, явно названными в запросе, и не придумывает лишние. Скрипт превращает JSON в `Filter` Qdrant с `FieldCondition` и прогоняет три русских запроса, печатая извлечённый JSON и полученный объект фильтра.

**Фильтрация точек в Qdrant.** `metadata_filtering.py` берёт примеры из `data.py`, считает эмбеддинги через FastEmbed, создаёт коллекцию `qdrant_filtering_documents` на `localhost:6333` и ищет по объединённому фильтру: `access_level == "public"`, `department == "research"` или `"marketing"` и категория, которая не должна совпадать. Затем показан `client.scroll` с фильтром и постраничной выдачей по offset.

## Запуск

```bash
uv run python -m src.modules.vector_search.extra.metadata_extraction
docker compose up -d qdrant
uv run python -m src.modules.vector_search.extra.metadata_filtering
```

`metadata_extraction.py` требует `LLM_BASE_URL`, `LLM_MODEL` и `LLM_API_KEY` в `.env`; к Qdrant он не подключается. `metadata_filtering.py` нужен запущенный Qdrant и модель FastEmbed, которая скачивается при первом запуске; ключ LLM не нужен. Вывод печатает условия фильтра, найденные точки с оценками и две страницы результатов scroll.

## Исходники

- [metadata_extraction.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/vector_search/extra/metadata_extraction.py)
- [metadata_filtering.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/vector_search/extra/metadata_filtering.py)
- [data.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/vector_search/extra/data.py)
- [src/components/utils.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/components/utils.py)

## Куда идти дальше

Посмотрите, как все части собираются вместе, в [каноническом RAG-пайплайне](../canonical-rag/), а затем научитесь измерять результат в статье [Оценка качества RAG](../evaluation/).
