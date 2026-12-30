---
title: "SQL RAG safety, evaluation and production practices"
description: "Read-only roles, SQL parsing, limits and row-level security for SQL RAG; self-correction and decomposition limits; execution accuracy and industry lessons."
---

A SQL RAG system generates code that runs against a real database. The model can make a syntax error, return a plausible wrong result or generate a destructive statement, so safety and evaluation are part of the pipeline, not an optional add-on.

## Safety

`UnsafePostgresSQLExecutor` executes generated SQL directly and commits the transaction. Its name is a warning: it can run `UPDATE`, `DROP TABLE` or `TRUNCATE`. The repository also contains `PostgresSQLExecutor`, which rolls back instead of committing, but neither replaces database permissions. For a real system:

- use a separate read-only PostgreSQL role with `SELECT` access only to allowed tables;
- keep an allowlist of tables and hide sensitive tables from search;
- parse generated SQL and allow only one `SELECT` statement, without semicolons or system tables;
- set row limits with `LIMIT`, a statement timeout and resource limits, and use row-level security for per-user filtering instead of a prompt reminder;
- log the question, generated SQL, user and result for incident review.

## Reliability and decomposition

A production loop returns execution errors such as a missing column or a bad function to the LLM and asks it to fix the SQL, limited to two or three attempts. Without a limit the loop can run forever and spend tokens. Decomposition handles complex questions by planning in natural language, building a chain of CTEs or running several dependent queries. Each extra model call adds latency and cost, so simple questions still use one query.

Self-correction fixes syntax errors and obvious semantic errors. It does not catch a query that executes successfully and returns a plausible but wrong result, which is why evaluation is needed. Neither self-correction nor decomposition is implemented in the repository's simple demo; they are the next step after the basic pipeline.

## Evaluation

Quality is usually measured with **execution accuracy**: run the reference SQL and the generated SQL on the same database and compare results. A question has many valid SQL formulations, so string comparison with a reference query is unreliable. Start with a test set of 50–100 questions from real user logs, analyst queries and synthetic examples; include joins, aggregations, dates, filters, ambiguous terms and questions with no answer. Store reference results or SQL with the schema version, compare numbers with rounding tolerance and compare row order only when `ORDER BY` matters.

Also track empty results (often a value-matching problem), syntax errors before and after self-correction, table retrieval recall, attempts per query, latency and token cost. A small test set grows when a production error is found; questions used for evaluating should not also be used as few-shot examples.

## Industry lessons

Industry systems face the same main problem: finding the right tables. Uber QueryGPT narrows context in stages (intent and domain, table search, column pruning). LinkedIn SQL Bot combines embeddings, a knowledge graph of tables and reranking, and adds a "fix with AI" action for failed queries; most sessions use correction rather than accepting the first query. Pinterest found that table retrieval, not SQL generation, determined the success rate. The common lesson is that metadata, descriptions and metric definitions matter as much as the model, and a full schema in the prompt works on a demo but fails on a corporate database.

## Source files

- [src/components/sql_query_executor.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/components/sql_query_executor.py)
- [src/architectures/sql_rag.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/architectures/sql_rag.py)

## Where to go next

Return to the [SQL RAG overview](../) or go to [Web RAG](../../web-rag/).
