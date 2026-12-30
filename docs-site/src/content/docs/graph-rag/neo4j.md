---
title: "Neo4j and Cypher for Graph RAG: queries and examples"
description: "Learn Cypher with Neo4j: create nodes and relationships, MERGE instead of duplicates, read and delete data, extract the schema and build a graph from text."
---

Neo4j stores nodes, relationships and properties separately and uses pointers to walk from one node to its neighbours (index-free adjacency). The Bolt protocol on port 7687 carries Cypher queries. Start the service with `docker compose up -d neo4j`; login is `neo4j` / `neo4j-password` and the browser UI is on `http://localhost:7474`.

## Cypher basics

Nodes have labels such as `:Person` and properties in `{...}`. `CREATE` adds a new pattern every time, so running it twice creates duplicates:

```cypher
CREATE (a:Person {name: 'Alice'})-[:FRIEND {since: 2020}]->(b:Person {name: 'Bob'})
```

`MERGE` matches an existing pattern or creates it:

```cypher
MERGE (p:Person {name: 'Alice'})
RETURN p
```

MERGE does not remove duplicates that already exist. `MATCH` with `WHERE` reads data, `SET` changes properties, `REMOVE` deletes a property or label, and `DELETE` removes relationships or a node without relationships. `DETACH DELETE` removes a node with all its relationships; `MATCH (n) DETACH DELETE n` clears the whole database.

The Python driver connects with a URL and credentials:

```python
from neo4j import GraphDatabase

driver = GraphDatabase.driver("neo4j://localhost:7687", auth=("neo4j", "neo4j-password"))
records, _, _ = driver.execute_query("MATCH (p:Person) RETURN count(p) AS count")
print(records[0]["count"])
driver.close()
```

## Schema and graph extraction

`Neo4jSchemaExtractor` calls `db.schema.nodeTypeProperties()` and `db.schema.relTypeProperties()`, builds a dictionary of labels and relationships with their first property type and formats the schema text that goes into the Text2Cypher prompt. On an empty database there is no schema yet.

`extract_graph_from_text.py` reads all markdown files from `src/datasets/ai_helpdesk/data/`, sends their combined text to an LLM with a strict Pydantic schema (`Person`, `Organization`, `Location`, `Event`, `Object`), prints the raw JSON answer and writes entities and relationships to Neo4j with `MERGE`. Nodes get labels `:Entity` and their type (`:Entity:Person`), properties are merged by `slug`, and relationships are created between matching slugs (`IS_MEMBER_OF`, `IS_PART_OF`, `LOCATED_AT`, `PARTICIPATED_IN`, `INVOLVED_IN`, `OWNED_BY`). All documents go into one prompt; for a larger corpus, extract per document and add a separate entity-resolution step.

## Examples

- `first_query.py` connects to Neo4j and runs `MATCH (p:Person) RETURN count(p)`; it prints the number of `Person` nodes, or `0` on an empty database.
- `schema_extraction.py` prints the schema as text using `Neo4jSchemaExtractor`.
- `extract_graph_from_text.py` prints the raw LLM JSON and populates the graph; it needs an LLM key and a running Neo4j.
- `graphrag_pipeline.py` builds `GraphRAG` from a Cypher executor, schema extractor and LLM, asks "Какие есть люди?" and prints the generated `CYPHER:` line followed by the answer. It needs a populated Neo4j and an LLM key.

```bash
uv run python -m src.modules.graph_rag.neo4j_examples.first_query
uv run python -m src.modules.graph_rag.neo4j_examples.schema_extraction
uv run python -m src.modules.graph_rag.neo4j_examples.extract_graph_from_text
uv run python -m src.modules.graph_rag.neo4j_examples.graphrag_pipeline
```

The scripts hardcode `neo4j://localhost:7687` and the login; only the LLM settings come from `src/settings.py`. The extracted graph depends on the model response, so node counts and answers differ between runs.

## Source files

- [first_query.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/graph_rag/neo4j_examples/first_query.py)
- [schema_extraction.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/graph_rag/neo4j_examples/schema_extraction.py)
- [extract_graph_from_text.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/graph_rag/neo4j_examples/extract_graph_from_text.py)
- [graphrag_pipeline.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/graph_rag/neo4j_examples/graphrag_pipeline.py)

## Where to go next

Compare with [Memgraph](../memgraph/), read [Advanced GraphRAG](../advanced-graphrag/), or return to the [Graph RAG overview](../).
