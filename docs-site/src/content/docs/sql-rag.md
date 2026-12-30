---
title: "SQL RAG and Text-to-SQL in Python: PostgreSQL guide"
description: "Turn a question into SQL with an LLM: compare schema-based and semantic SQL RAG, prepare PostgreSQL with pgvector and run both examples."
---

SQL RAG answers questions from relational data. Instead of searching text chunks, the system builds a context from the database schema, asks an LLM to generate a SQL query for the question, executes the query and passes the rows back to the model. A vector RAG can find chunks that mention orders and March, but it cannot compute an exact sum or average; the database already has the right data, indexes and access rules.

**Text-to-SQL** is the part that turns a natural language question into a SQL query. A simple pipeline has five steps:

1. The user asks a question.
2. The schema extractor reads tables, columns, types and foreign keys from PostgreSQL.
3. The LLM writes SQL using the question and the schema.
4. The executor runs the query.
5. The LLM receives the rows as context and writes an answer.

```mermaid
flowchart LR
  Q["Question"] --> C["Schema and semantic context"]
  C --> L["LLM writes SQL"]
  Q --> L
  L --> DB["PostgreSQL"]
  DB --> R["Result rows"]
  R --> A["LLM answer"]
  Q --> A
```

## Why the whole schema is not enough

A real database has hundreds of tables and thousands of columns. Passing all of them to the prompt is expensive, distracts the model and still misses business meaning: cryptic table names, values stored in another language (`Germany` vs `Германия`, `paid` vs `оплачен`), metrics such as revenue that different analysts define differently, and SQL dialects that differ between databases. A production SQL RAG retrieves only the relevant tables, columns, example queries, metric definitions and values before asking for SQL. This step is **schema linking**; the [schema linking and semantic layer](./schema-linking/) page shows how the repository does it.

## Simple SQL RAG

`simple_sql_rag.py` creates `SQLRAG` with `UnsafePostgresSQLExecutor` and `PostgresSQLSchemaExtractor`. The extractor reads `information_schema.columns` and foreign keys, then formats two blocks: `Tables and columns:` and `Foreign keys:`. `SQLRAG` sends the question and schema to the LLM, repairs the response with `repair_sql_string`, prints `SQL:` and executes the query. The model is told to use only the provided tables and columns and to generate a read-only `SELECT`.

The simple pipeline follows whatever formula the model invents, misses values stored under different names and does not feed execution errors back for another attempt. A semantic variant builds a richer context from a semantic layer and can return different numbers for the same question; the difference is shown on the [schema linking page](./schema-linking/).

## Prepare the database

The synthetic store schema in `init_database.py` has tables `countries`, `customers`, `categories`, `suppliers`, `products`, `orders`, `order_items`, `payments` and `reviews`. It uses PostgreSQL with pgvector from `docker-compose.yaml`: host `localhost`, port `5433`, user `postgres`, password `password`, database `postgres`. Connection settings come from `POSTGRES_HOST`, `POSTGRES_PORT`, `POSTGRES_USER`, `POSTGRES_PASSWORD` and `POSTGRES_DB` in `.env` if you change the defaults.

```bash
docker compose up -d postgres
uv run python -m src.modules.sql_based.init_database
```

`init_database.py` drops and recreates the tables, fills them with deterministic sample data (`random.seed(42)`) and prints the row count for every table. The store schema is described in `schema.md`.

## Run the demos

```bash
uv run python -m src.modules.sql_based.init_semantic_layer
uv run python -m src.modules.sql_based.simple_sql_rag
uv run python -m src.modules.sql_based.semantic_sql_rag
```

`init_semantic_layer.py` builds the semantic layer described on the [schema linking page](./schema-linking/). Both demos need a running PostgreSQL with the initialized database, `LLM_BASE_URL`, `LLM_MODEL` and `LLM_API_KEY` in `.env`; the semantic demo also needs the layer and downloads embedding and reranker models on first run. `SQLRAG` prints the generated query as `SQL:`, then the answer as `Ответ: ...`; the semantic extractor also prints which tables, values, metrics and examples it selected.

## Explore the module

- [Schema linking and semantic layer](./schema-linking/): why the full schema does not scale, metrics and dimensions, hybrid table search, RRF, cross-encoder, the foreign-key graph and value matching.
- [Safety, evaluation and production](./safety-and-evaluation/): read-only access, SQL parsing, limits, self-correction, decomposition, execution accuracy and lessons from Uber, LinkedIn and Pinterest.

## Source files

- [init_database.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/sql_based/init_database.py)
- [simple_sql_rag.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/sql_based/simple_sql_rag.py)
- [schema.md](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/sql_based/schema.md)
- [src/architectures/sql_rag.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/architectures/sql_rag.py)
- [src/components/sql_schema_extractors.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/components/sql_schema_extractors.py)
- [src/components/sql_query_executor.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/components/sql_query_executor.py)

## Where to go next

Next, retrieve knowledge from the live web: [Web RAG](../web-rag/).
