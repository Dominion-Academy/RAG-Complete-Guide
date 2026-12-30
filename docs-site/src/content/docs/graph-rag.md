---
title: "Graph RAG with Neo4j and Memgraph"
description: "Use a knowledge graph for RAG: extract entities and relationships, inspect the graph schema, generate Cypher queries and answer questions with Neo4j and Memgraph."
---

Graph RAG stores knowledge as nodes and relationships instead of flat text chunks. A graph database can answer questions that require following links: who works at which company, which event happened in which city, which object belongs to which person. The pipeline extracts a schema from the graph, asks an LLM to write a Cypher query for the question, runs the query and passes the result back to the LLM as context.

## Services and ports

`docker-compose.yaml` defines two graph databases. Neo4j is available on `neo4j://localhost:7687` with login `neo4j` and password `neo4j-password`; the browser UI is on port 7474. Memgraph Core exposes port 7600 (mapped to its Bolt port) with login `memgraph` and password `memgraph-password`; Memgraph Lab runs on port 3003. Start only what you need:

```bash
docker compose up -d neo4j
docker compose up -d memgraph_core memgraph_lab
```

## Neo4j examples

- `first_query.py` connects to Neo4j and runs `MATCH (p:Person) RETURN count(p)`; it prints the number of `Person` nodes.
- `schema_extraction.py` uses `Neo4jSchemaExtractor` to read node labels, relationship types and properties and prints the schema as text.
- `extract_graph_from_text.py` reads all markdown files from `src/datasets/ai_helpdesk/data/`, sends the text to an LLM with a strict Pydantic schema (`Person`, `Organization`, `Location`, `Event`, `Object`) and writes entities and relationships to Neo4j with `MERGE`. It needs an LLM key and a running Neo4j; run it before the pipeline demo to populate the graph.
- `graphrag_pipeline.py` builds `GraphRAG` from a Cypher executor, schema extractor and LLM, asks a question and prints the generated answer. It needs a populated Neo4j and an LLM key.

```bash
uv run python -m src.modules.graph_rag.neo4j_examples.first_query
uv run python -m src.modules.graph_rag.neo4j_examples.schema_extraction
uv run python -m src.modules.graph_rag.neo4j_examples.extract_graph_from_text
uv run python -m src.modules.graph_rag.neo4j_examples.graphrag_pipeline
```

The Neo4j examples use the `neo4j` driver with the connection URL and credentials hardcoded in each script (`neo4j://localhost:7687`, `neo4j` / `neo4j-password`); only the LLM settings come from `src/settings.py`. `extract_graph_from_text.py` and `graphrag_pipeline.py` need `LLM_BASE_URL`, `LLM_MODEL` and `LLM_API_KEY` in `.env`. On an empty Neo4j database `first_query.py` prints `0`, and `schema_extraction.py` has no schema to describe yet.

## Memgraph examples

- `first_query.py` clears the database, creates a node `FirstNode` with a message and prints `Hello, World!`.
- `ogm.py` uses GQLAlchemy object-graph mapping: `User` and `Friend` classes become nodes and relationships, then the script updates Alice's age.
- `query_building.py` builds the same kind of operations with GQLAlchemy's declarative query builder: `create`, `match`, `set_` and Python node classes.

```bash
uv run python -m src.modules.graph_rag.memgraph_examples.first_query
uv run python -m src.modules.graph_rag.memgraph_examples.ogm
uv run python -m src.modules.graph_rag.memgraph_examples.query_building
```

Every Memgraph demo begins with `MATCH (n) DETACH DELETE n`, so it deletes existing nodes in the connected database. Use a local development instance only.

## Source files

- [first_query.py (Neo4j)](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/graph_rag/neo4j_examples/first_query.py)
- [schema_extraction.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/graph_rag/neo4j_examples/schema_extraction.py)
- [graphrag_pipeline.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/graph_rag/neo4j_examples/graphrag_pipeline.py)
- [extract_graph_from_text.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/graph_rag/neo4j_examples/extract_graph_from_text.py)
- [first_query.py (Memgraph)](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/graph_rag/memgraph_examples/first_query.py)
- [ogm.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/graph_rag/memgraph_examples/ogm.py)
- [query_building.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/graph_rag/memgraph_examples/query_building.py)
- [src/architectures/graph_rag.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/architectures/graph_rag.py)
- [src/components/graph_schema_extractors.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/components/graph_schema_extractors.py)
- [src/components/graph_query_executor.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/components/graph_query_executor.py)

## Where to go next

Another structured source is a relational database. Continue with [SQL RAG and Text-to-SQL](../sql-rag/).
