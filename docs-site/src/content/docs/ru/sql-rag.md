---
title: "SQL RAG и Text-to-SQL на Python"
description: "Превращаем вопрос в SQL с помощью LLM: сравниваем schema-based и семантический SQL RAG, готовим PostgreSQL с pgvector и запускаем оба примера."
---

SQL RAG отвечает на вопросы по реляционным данным. Вместо поиска по текстовым чанкам система читает схему базы, просит LLM сгенерировать SQL-запрос под вопрос, выполняет запрос и передаёт результат обратно модели. В гиде два варианта: простой, который отправляет модели исходную схему таблиц, и семантический, который сначала ищет в подготовленном семантическом слое.

## Подготовка базы

Синтетическая схема магазина в `init_database.py` содержит таблицы `countries`, `customers`, `categories`, `suppliers`, `products`, `orders`, `order_items`, `payments` и `reviews`. Используется PostgreSQL с расширением pgvector из `docker-compose.yaml`: хост `localhost`, порт `5433`, пользователь `postgres`, пароль `password`, база `postgres`. Укажите те же значения в `.env`, если ваши настройки отличаются (`POSTGRES_HOST`, `POSTGRES_PORT`, `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_DB`).

```bash
docker compose up -d postgres
uv run python -m src.modules.sql_based.init_database
```

`init_database.py` удаляет и пересоздаёт таблицы, заполняет их детерминированными тестовыми данными (`random.seed(42)`) и печатает число строк в каждой таблице.

## Семантический слой

`init_semantic_layer.py` строит семантический слой по `semantic_layer.yaml`: таблицы `rules`, `table_docs`, `metrics`, `query_examples` и `column_values` хранят описания, примеры вопросов с SQL, определения метрик и значения колонок вместе с эмбеддингами FastEmbed. Перед записью скрипт проверяет каждый пример SQL на базе. Запускайте после `init_database.py`:

```bash
uv run python -m src.modules.sql_based.init_semantic_layer
```

Скрипт печатает число строк в каждой таблице семантического слоя. Схема слоя описана в `semantic_schema.md`, схема магазина — в `schema.md`.

## Простой и семантический SQL RAG

- `simple_sql_rag.py` создаёт `SQLRAG` с `UnsafePostgresSQLExecutor` и `PostgresSQLSchemaExtractor`. Экстрактор читает схему PostgreSQL, LLM генерирует SQL, исполнитель запускает запрос, а модель превращает строки в ответ. Скрипт печатает `Ответ: ...` и требует ключ LLM в `.env`.
- `semantic_sql_rag.py` использует `PostgresSQLSemanticContextExtractor` с эмбеддингами FastEmbed и `FastEmbedReranker("jinaai/jina-reranker-v2-base-multilingual")`. Он находит подходящие записи семантического слоя, собирает контекст для генерации SQL и отвечает так же, как простой вариант. Нужны инициализированный семантический слой и ключ LLM.

```bash
uv run python -m src.modules.sql_based.simple_sql_rag
uv run python -m src.modules.sql_based.semantic_sql_rag
```

Обоим демо нужен запущенный Postgres с инициализированной базой; семантическому ещё нужен семантический слой, а при первом запуске может скачаться модель реранкера. Имя `UnsafePostgresSQLExecutor` — предупреждение: он выполняет сгенерированный SQL напрямую, поэтому используйте локальную учебную базу, а не продакшен-данные.

## Исходники

- [init_database.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/sql_based/init_database.py)
- [init_semantic_layer.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/sql_based/init_semantic_layer.py)
- [simple_sql_rag.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/sql_based/simple_sql_rag.py)
- [semantic_sql_rag.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/sql_based/semantic_sql_rag.py)
- [schema.md](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/sql_based/schema.md)
- [semantic_schema.md](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/sql_based/semantic_schema.md)
- [semantic_layer.yaml](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/sql_based/semantic_layer.yaml)
- [src/architectures/sql_rag.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/architectures/sql_rag.py)
- [src/components/sql_schema_extractors.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/components/sql_schema_extractors.py)
- [src/components/sql_query_executor.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/components/sql_query_executor.py)

## Куда идти дальше

Дальше — поиск знаний в живом интернете: [Web RAG](../web-rag/).
