---
title: "SQL RAG and Text-to-SQL in Python"
description: "Turn a question into SQL with an LLM: compare schema-based and semantic SQL RAG, prepare PostgreSQL with pgvector and run both examples."
---

SQL RAG answers questions from relational data. Instead of searching text chunks, the system reads the database schema, asks an LLM to generate a SQL query for the question, executes the query and passes the result back to the model. The guide shows two variants: a simple one that sends the raw table schema to the model and a semantic one that searches a prepared semantic layer first.

## Prepare the database

The synthetic store schema in `init_database.py` has tables `countries`, `customers`, `categories`, `suppliers`, `products`, `orders`, `order_items`, `payments` and `reviews`. It uses PostgreSQL with the pgvector extension from `docker-compose.yaml`: host `localhost`, port `5433`, user `postgres`, password `password`, database `postgres`. Set the same values in `.env` if your defaults differ (`POSTGRES_HOST`, `POSTGRES_PORT`, `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_DB`).

```bash
docker compose up -d postgres
uv run python -m src.modules.sql_based.init_database
```

`init_database.py` drops and recreates the tables, fills them with deterministic sample data (`random.seed(42)`) and prints the row count for every table.

## Semantic layer

`init_semantic_layer.py` builds a semantic layer from `semantic_layer.yaml`: tables `rules`, `table_docs`, `metrics`, `query_examples` and `column_values` store descriptions, example questions with SQL, metric definitions and column values together with FastEmbed embeddings. Before writing anything it validates every example SQL query against the database. Run it after `init_database.py`:

```bash
uv run python -m src.modules.sql_based.init_semantic_layer
```

The script prints the number of rows in each semantic-layer table. The schema of this layer is described in `semantic_schema.md`; the store schema is in `schema.md`.

## Simple and semantic SQL RAG

- `simple_sql_rag.py` creates `SQLRAG` with `UnsafePostgresSQLExecutor` and `PostgresSQLSchemaExtractor`. The extractor reads the PostgreSQL schema, the LLM generates SQL, the executor runs it and the model turns the rows into an answer. The script prints `Ответ: ...` and needs an LLM key in `.env`.
- `semantic_sql_rag.py` uses `PostgresSQLSemanticContextExtractor` with FastEmbed embeddings and `FastEmbedReranker("jinaai/jina-reranker-v2-base-multilingual")`. It finds relevant semantic-layer entries, builds the context for SQL generation and then answers in the same way. It needs the semantic layer initialized by `init_semantic_layer.py` and an LLM key.

```bash
uv run python -m src.modules.sql_based.simple_sql_rag
uv run python -m src.modules.sql_based.semantic_sql_rag
```

Both demos need a running Postgres with the initialized database; the semantic demo also needs the semantic layer and may download the reranker model on first run. The class name `UnsafePostgresSQLExecutor` is a warning: it executes generated SQL directly, so use a local training database, not production data.

## Source files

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

## Where to go next

Next, retrieve knowledge from the live web: [Web RAG](../web-rag/).
