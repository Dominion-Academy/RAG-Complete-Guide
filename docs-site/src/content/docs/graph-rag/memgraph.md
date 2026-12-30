---
title: "Memgraph for Graph RAG: GQLAlchemy, Lab and GraphChat"
description: "Run Memgraph examples with GQLAlchemy: object-graph mapping, query building, clearing local data and comparing Memgraph with Neo4j for graph RAG."
---

Memgraph is an in-memory graph database written in C++, compatible with Bolt and Cypher and bundled with the MAGE graph algorithms. It also has a Python object-graph mapper, `gqlalchemy`. In `docker-compose.yaml`, Memgraph Core exposes port 7600 (mapped to its Bolt port) with login `memgraph` and password `memgraph-password`; Memgraph Lab runs on port 3003.

```bash
docker compose up -d memgraph_core memgraph_lab
```

## Examples

- `first_query.py` clears the database, creates a node `FirstNode` with a message and prints `Hello, World!`.
- `ogm.py` uses GQLAlchemy object-graph mapping: `User` and `Friend` classes become nodes and relationships, then the script updates Alice's age.
- `query_building.py` builds the same kind of operations with GQLAlchemy's declarative query builder: `create`, `match`, `set_` and Python node classes.

```bash
uv run python -m src.modules.graph_rag.memgraph_examples.first_query
uv run python -m src.modules.graph_rag.memgraph_examples.ogm
uv run python -m src.modules.graph_rag.memgraph_examples.query_building
```

Every Memgraph demo begins with `MATCH (n) DETACH DELETE n`, so it deletes existing nodes in the connected database. Use a local development instance only.

Memgraph Lab on port 3003 provides a GraphChat interface for asking questions about the graph through an LLM. Give it read-only access on real data: the course example shows the agent searching for "Spider-Man" by an approximate name, listing nodes and then refining the query.

## Neo4j compared with Memgraph

Neo4j stores data on disk with a cache and uses Java; it provides ACID transactions, a large ecosystem and separate vector indexes. Memgraph keeps the graph in memory, is written in C++ and targets low-latency traversal and built-in graph analytics. Both speak Cypher over Bolt; for the examples in this guide the difference is mainly deployment and the Python client.

| Aspect | Memgraph | Neo4j |
|---|---|---|
| Storage | In memory | Disk with cache |
| Traversal | Very fast on live data | Depends on disk and cache |
| Graph algorithms | MAGE, on the live graph | On snapshots or additional libraries |
| Ecosystem | Smaller, with Lab and GraphChat | Larger, ACID, browser UI |

## Source files

- [first_query.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/graph_rag/memgraph_examples/first_query.py)
- [ogm.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/graph_rag/memgraph_examples/ogm.py)
- [query_building.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/graph_rag/memgraph_examples/query_building.py)

## Where to go next

Read [Advanced GraphRAG](../advanced-graphrag/), go to [Neo4j and Cypher](../neo4j/), or return to the [Graph RAG overview](../).
