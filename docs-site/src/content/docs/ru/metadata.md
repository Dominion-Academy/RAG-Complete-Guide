---
title: "Метаданные в RAG: извлечение и фильтрация в Qdrant"
description: "Зачем нужны фильтры по payload в RAG, как извлечь фильтры метаданных из запроса с помощью LLM и применить фильтры и полнотекстовый индекс в Qdrant."
---

Метаданные добавляют чанкам структуру: подразделение, уровень доступа, рейтинг, категорию, дату. Семантическая близость сама по себе не отличит регламент 2026 года от редакции 2018-го, официальный документ HR от сообщения в чате или инструкцию для Москвы от инструкции для Астаны. Фильтрация по payload сужает поиск ещё до сравнения векторов и удерживает ответ в нужной части базы знаний.

## Два примера

**Извлечение фильтров из запроса.** `metadata_extraction.py` определяет `LLMMetadataExtractor`. Модель получает описание допустимых полей: `department` со значениями `research`, `engineering`, `marketing` и `rating` от 0 до 5 с ключами `min_rating`/`max_rating`. Она возвращает небольшой JSON только с фильтрами, явно названными в запросе, не придумывает лишние и отдаёт `{}`, если фильтров нет. Например, «Мне нужны хорошие статьи из R&D» превращается в `{"department": "research", "min_rating": 4}`. Скрипт переводит JSON в `Filter` Qdrant с `FieldCondition` и прогоняет три русских запроса, печатая извлечённый JSON и полученный объект фильтра. Просить у модели сначала доменные поля, а затем отдельно сопоставлять их с условиями Qdrant выгоднее: промпт остаётся коротким, а маппинг легко проверить. К Qdrant этот скрипт не подключается.

**Фильтрация точек в Qdrant.** `metadata_filtering.py` берёт примеры из `data.py`, считает эмбеддинги через FastEmbed, создаёт коллекцию `qdrant_filtering_documents` на `localhost:6333` и выполняет два запроса: простой `must` для `access_level == "public"` и `department == "research"`, затем объединённый фильтр. После этого показан `client.scroll` с фильтром и постраничной выдачей по offset.

```python
from qdrant_client.models import FieldCondition, Filter, MatchValue

query_filter = Filter(
    must=[FieldCondition(key="access_level", match=MatchValue(value="public"))],
    should=[
        FieldCondition(key="department", match=MatchValue(value="research")),
        FieldCondition(key="department", match=MatchValue(value="marketing")),
    ],
    must_not=[
        FieldCondition(key="category", match=MatchValue(value="медицина")),
    ],
)
```

Секции фильтра работают как булева логика: `must` — И, `should` — ИЛИ, `must_not` — исключение. Условия бывают точным `MatchValue`, `MatchAny`, `MatchExcept`, числовым `Range`, `DatetimeRange` и `IsEmptyCondition`. Фильтры применяются до обхода графа HNSW, поэтому векторный поиск идёт только по точкам, прошедшим условие.

## Индексы, полнотекстовый поиск и scroll

- **Индексы payload** ускоряют фильтрацию: Qdrant строит обратный индекс от значения к id точек. Индексируйте поле только для частых фильтров, потому что каждый индекс занимает память; сильнее всего помогают поля с высокой кардинальностью и хорошей избирательностью. Индексы создают до загрузки данных, с типом `keyword`, `integer`, `float`, `bool` или `datetime` подходящим под поле.
- **Полнотекстовый индекс** — это индекс payload с токенизатором, приведением к нижнему регистру, стеммером и стоп-словами. После его создания `MatchTextAny` находит точки хотя бы с одним из слов, а `MatchPhrase` ищет фразу; обоим нужен текстовый индекс, а для фразы ещё и `phrase_matching=True`.
- **Scroll** возвращает точки по фильтру без векторного поиска, страницами. Каждый вызов отдаёт записи и `offset` для следующей страницы; когда записи кончились, `offset` равен `None`.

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
