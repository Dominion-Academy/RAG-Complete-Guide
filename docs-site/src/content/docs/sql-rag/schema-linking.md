---
title: "SQL RAG schema linking and semantic layer in PostgreSQL"
description: "See how semantic SQL RAG builds context: the semantic layer, hybrid table search, RRF, cross-encoder reranking, foreign-key graph expansion and value matching."
---

The [SQL RAG overview](../) showed the simple pipeline: extract the `public` schema and ask the LLM for SQL. That works for a few tables and fails when the database has hundreds of tables, cryptic names and metrics without a shared definition. This page describes how the repository's semantic variant retrieves the right tables, columns, values and rules.

## Semantic layer

`init_semantic_layer.py` builds a semantic layer from `semantic_layer.yaml` in a separate PostgreSQL schema `semantic_layer`. Keeping it separate means descriptions and examples do not appear in the raw `public` schema. The layer stores five kinds of data:

- `rules`: dialect and style rules, such as PostgreSQL 17 syntax, ISO dates and `LIMIT 100`. All rules are added to every prompt.
- `table_docs`: table description, column descriptions, synonyms and a searchable document per table, with an embedding and a full-text `tsv` index.
- `metrics`: metrics, dimensions and glossary terms with descriptions, SQL fragments, filters and synonyms. A metric such as revenue is defined once, for example `SUM(order_items.quantity * order_items.unit_price)` with the filter `orders.status IN ('paid', 'shipped', 'delivered')`.
- `query_examples`: validated question and SQL pairs. The embeddings index the question text; the SQL is stored as metadata.
- `column_values`: distinct values of categorical columns with their cardinality and embeddings.

Before writing anything, the script executes every example SQL against the database and raises an error if one fails: a wrong example is worse than no example. It also creates HNSW indexes for embeddings and GIN indexes for full-text and trigram search, fills the tables and prints row counts. Build it after `init_database`:

```bash
uv run python -m src.modules.sql_based.init_semantic_layer
```

The layer schema is described in `semantic_schema.md`.

## How the context is built

`semantic_sql_rag.py` uses `PostgresSQLSemanticContextExtractor` with `FastEmbedEmbeddingsModel` and `FastEmbedReranker("jinaai/jina-reranker-v2-base-multilingual")`:

```python
extractor = PostgresSQLSemanticContextExtractor(
    conn,
    embeddings_model=FastEmbedEmbeddingsModel(SEMANTIC_EMBEDDINGS_MODEL),
    reranker=FastEmbedReranker("jinaai/jina-reranker-v2-base-multilingual"),
)
```

The extractor builds the prompt context in six steps:

1. **Hybrid table search.** The question is matched against `table_docs` by vector search and full-text search (`tsv`). Each retriever returns 8 candidates, then `RRFReranker` merges the two lists.
2. **Cross-encoder reranking.** The cross-encoder scores the question with each table description and keeps 4 anchor tables. The reranker can lose join tables such as `orders` or `order_items`, so the next step adds them back.
3. **Foreign-key graph expansion.** Tables are nodes and foreign keys are edges. For every pair of anchor tables, a BFS finds the shortest path up to 4 edges, and intermediate tables are added to the set. This is the same graph idea as [Graph RAG](../../graph-rag/), except the schema graph already exists in database metadata and is exact.
4. **DDL with descriptions.** For the selected tables the context lists columns, types, primary keys, `REFERENCES` foreign keys and descriptions from `table_docs`.
5. **Values.** Columns with 10 or fewer distinct values are included in full. For high-cardinality columns, words and word pairs from the question are embedded and matched against `column_values` with a cosine threshold of 0.6. For example, a mention of `Германия` can match the stored value `Germany`. The schema extractor's comments do not carry `COMMENT ON COLUMN` text for the simple pipeline; the semantic layer supplies descriptions in `table_docs`.
6. **Business terms and examples.** Metrics, dimensions and glossary entries are found by vector search (top 3, score threshold 0.3). Similar question-SQL pairs are selected by question embedding (top 3). The final context contains sections `Rules`, `Business definitions`, `Tables and columns`, `Values stored in the database` and `Examples of similar questions with correct SQL`.

## Simple vs semantic runs

Both demos ask "Какая выручка у постоянных клиентов из Германии за 2025 год?" In a course run the simple pipeline printed `41506.00` and the semantic pipeline printed `39888.00`. The simple model chose its own revenue formula and definition of a repeat customer; the semantic layer used paid and non-cancelled orders, at least two non-cancelled orders per customer and order dates instead of payment dates. Values depend on the generated SQL and the model.

`SQLRAG` prints the generated query as `SQL:` and the answer as `Ответ: ...`; the semantic extractor also prints which tables, values, metrics and examples it selected. The first run downloads the embedding and reranker models. Both need PostgreSQL and `.env` settings as described in the [SQL RAG overview](../).

## Source files

- [init_semantic_layer.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/sql_based/init_semantic_layer.py)
- [semantic_sql_rag.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/sql_based/semantic_sql_rag.py)
- [semantic_schema.md](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/sql_based/semantic_schema.md)
- [semantic_layer.yaml](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/sql_based/semantic_layer.yaml)
- [src/components/sql_schema_extractors.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/components/sql_schema_extractors.py)

## Where to go next

Read [Safety, evaluation and production](../safety-and-evaluation/) or return to the [SQL RAG overview](../).
