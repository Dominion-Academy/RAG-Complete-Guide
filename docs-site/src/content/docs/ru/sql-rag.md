---
title: "SQL RAG и Text-to-SQL на Python с Postgres и pgvector"
description: "Как превратить вопрос в SQL с помощью LLM: простой и семантический SQL RAG, подготовка PostgreSQL с pgvector и запуск демо из репозитория."
---

SQL RAG отвечает на вопросы по реляционным данным. Вместо поиска по текстовым чанкам система собирает контекст из схемы базы, просит LLM сгенерировать SQL-запрос под вопрос, выполняет запрос и передаёт строки обратно модели. Векторный RAG найдёт куски, где упоминаются заказы и март, но не посчитает точную сумму или средний чек; нужные данные уже лежат в базе вместе с индексами и правами доступа.

**Text-to-SQL** — часть пайплайна, которая превращает вопрос на естественном языке в SQL-запрос. Простой пайплайн состоит из пяти шагов:

1. Пользователь задаёт вопрос.
2. Экстрактор читает из PostgreSQL таблицы, колонки, типы и внешние ключи.
3. LLM пишет SQL по вопросу и схеме.
4. Исполнитель выполняет запрос.
5. Модель получает строки как контекст и формулирует ответ.

```mermaid
flowchart LR
  Q["Вопрос"] --> C["Схема и семантический контекст"]
  C --> L["LLM пишет SQL"]
  Q --> L
  L --> DB["PostgreSQL"]
  DB --> R["Строки результата"]
  R --> A["Ответ LLM"]
  Q --> A
```

## Почему всей схемы недостаточно

В реальной базе сотни таблиц и тысячи колонок. Передавать всё в промпт дорого, модель отвлекается на лишние таблицы и всё равно не видит бизнес-смысла: имена таблиц неочевидны, значения хранятся на другом языке (`Germany` против «Германия», `paid` против «оплачен»), метрику вроде выручки разные аналитики считают по-разному, а диалекты SQL различаются между базами. Производственный SQL RAG достаёт только нужные таблицы, колонки, примеры запросов, определения метрик и значения. Этот шаг называют **schema linking**; как это устроено в репозитории, показано на странице [Schema linking и семантический слой](./schema-linking/).

## Простой SQL RAG

`simple_sql_rag.py` создаёт `SQLRAG` с `UnsafePostgresSQLExecutor` и `PostgresSQLSchemaExtractor`. Экстрактор читает `information_schema.columns` и внешние ключи, затем собирает два блока: `Tables and columns:` и `Foreign keys:`. `SQLRAG` отправляет вопрос и схему в LLM, чинит ответ через `repair_sql_string`, печатает `SQL:` и выполняет запрос. Модели сказано использовать только таблицы и колонки из схемы и генерировать только читающий `SELECT`.

Простой пайплайн берёт формулу, которую придумала модель, не находит значения под другим написанием и не возвращает ошибку выполнения на следующую попытку. Семантический вариант строит более богатый контекст по семантическому слою и может вернуть другие числа на том же вопросе; разница показана на странице [Schema linking и семантический слой](./schema-linking/).

## Подготовка базы

Синтетическая схема магазина в `init_database.py` содержит таблицы `countries`, `customers`, `categories`, `suppliers`, `products`, `orders`, `order_items`, `payments` и `reviews`. Используется PostgreSQL с расширением pgvector из `docker-compose.yaml`: хост `localhost`, порт `5433`, пользователь `postgres`, пароль `password`, база `postgres`. Параметры подключения берутся из `POSTGRES_HOST`, `POSTGRES_PORT`, `POSTGRES_USER`, `POSTGRES_PASSWORD` и `POSTGRES_DB` в `.env`, если значения отличаются.

```bash
docker compose up -d postgres
uv run python -m src.modules.sql_based.init_database
```

`init_database.py` удаляет и пересоздаёт таблицы, заполняет их детерминированными тестовыми данными (`random.seed(42)`) и печатает число строк в каждой таблице. Схема магазина описана в `schema.md`.

## Запуск демо

```bash
uv run python -m src.modules.sql_based.init_semantic_layer
uv run python -m src.modules.sql_based.simple_sql_rag
uv run python -m src.modules.sql_based.semantic_sql_rag
```

`init_semantic_layer.py` строит семантический слой, описанный на странице [Schema linking и семантический слой](./schema-linking/). Обоим демо нужны запущенный PostgreSQL с инициализированной базой, `LLM_BASE_URL`, `LLM_MODEL` и `LLM_API_KEY` в `.env`; семантическому ещё нужен слой и при первом запуске скачиваются модели эмбеддингов и реранкера. `SQLRAG` печатает сгенерированный запрос строкой `SQL:`, затем ответ `Ответ: ...`; семантический экстрактор ещё печатает, какие таблицы, значения, метрики и примеры он выбрал.

## Разделы модуля

- [Schema linking и семантический слой](./schema-linking/): почему вся схема не масштабируется, метрики и измерения, гибридный поиск таблиц, RRF, кросс-энкодер, граф внешних ключей и сопоставление значений.
- [Безопасность, оценка и продакшен](./safety-and-evaluation/): доступ только на чтение, разбор SQL, лимиты, самоисправление, декомпозиция, execution accuracy и опыт Uber, LinkedIn и Pinterest.

## Исходники

- [init_database.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/sql_based/init_database.py)
- [simple_sql_rag.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/sql_based/simple_sql_rag.py)
- [schema.md](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/sql_based/schema.md)
- [src/architectures/sql_rag.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/architectures/sql_rag.py)
- [src/components/sql_schema_extractors.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/components/sql_schema_extractors.py)
- [src/components/sql_query_executor.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/components/sql_query_executor.py)

## Куда идти дальше

Дальше — поиск знаний в живом интернете: [Web RAG](../web-rag/).
