---
title: "Graph RAG with Neo4j and Memgraph: graphs for retrieval"
description: "Use a knowledge graph for RAG: model entities and relationships, generate Cypher with an LLM, build a graph from text and answer multi-hop questions."
---

Vector search finds chunks that look similar to a question. It does not follow relationships: which companies in one fund are linked to lawsuits against companies in another, how a person's role changed from March to September, or which risks appear across every 2024 report. Graph RAG stores knowledge as nodes and typed relationships and answers such questions by traversing the graph.

A graph is worth the cost when a domain has many named entities and relationships, questions need multiple hops or corpus-wide aggregation, and the chain of facts should be explainable. For local questions answerable from one passage, a small document set or a tight extraction budget, vector search is simpler and cheaper. Designing a graph schema is expert work: changing node types and relationship names later is harder than re-indexing flat chunks, and extracted entities need deduplication.

## Graph basics and knowledge graphs

A graph has **nodes** (vertices) and **edges** (relationships). Edges can be directed; the repo works mostly with directed graphs. A **knowledge graph** is a directed attributed graph: nodes carry a label (type) and properties, edges have a relationship type and optional properties. A fact is written as a triple:

```text
(Alice) -[WORKS_AT {since: 2020}]-> (Acme)
```

The course uses the POLE+O entity types: **Person**, **Organization**, **Location**, **Event** and **Object**. The repository's extractor follows the same set in its Pydantic schema. Relationships are domain-specific: the helpdesk graph uses `IS_MEMBER_OF`, `IS_PART_OF`, `LOCATED_AT`, `PARTICIPATED_IN`, `INVOLVED_IN` and `OWNED_BY`.

Two practical problems appear when a graph is built from text. Different spellings of one entity must be merged (**entity resolution**), and an LLM asked to extract entities from too many documents at once tends to lose details, so documents are usually processed separately and linked afterwards.

## How GraphRAG works

```mermaid
flowchart LR
  Q["Question"] --> G["LLM writes Cypher"]
  S["Graph schema"] --> G
  G --> DB["Neo4j or Memgraph"]
  DB --> R["Query records"]
  Q --> R2["Question and records"]
  R --> R2
  R2 --> L["LLM writes answer"]
  L --> A["Answer"]
```

The pipeline extracts a schema from the graph, asks an LLM to write a Cypher query for the question, runs the query and passes the returned records back to the LLM as context. That is two LLM calls: Text2Cypher and the final answer.

The Text2Cypher prompt includes the question and the current schema, and the model is told to use only the provided node labels, relationship types and properties. In `GraphRAG._retrieve`, the generated query is repaired, printed as `CYPHER:` and sent directly to the executor. It is not validated and not restricted to read-only queries, so use a local training database. The records become `str(records)` in the final user prompt. `Neo4jSchemaExtractor` gets labels and properties through `db.schema.nodeTypeProperties()` and `db.schema.relTypeProperties()`; it keeps the first reported property type for each property.

## Services and ports

`docker-compose.yaml` defines two graph databases. Neo4j is available on `neo4j://localhost:7687` with login `neo4j` and password `neo4j-password`; the browser UI is on port 7474. Memgraph Core exposes port 7600 (mapped to its Bolt port) with login `memgraph` and password `memgraph-password`; Memgraph Lab runs on port 3003. Start only what you need:

```bash
docker compose up -d neo4j
docker compose up -d memgraph_core memgraph_lab
```

## Explore the module

- [Neo4j and Cypher](./neo4j/): labels and properties, `CREATE` vs `MERGE`, reading and deleting data, schema extraction, building a graph with an LLM and the Text2Cypher pipeline.
- [Memgraph](./memgraph/): GQLAlchemy examples, GraphChat and the comparison with Neo4j.
- [Advanced GraphRAG](./advanced-graphrag/): Microsoft GraphRAG, local and global search, DRIFT, LazyGraphRAG and LightRAG.

## Source files

- [src/architectures/graph_rag.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/architectures/graph_rag.py)
- [src/components/graph_schema_extractors.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/components/graph_schema_extractors.py)
- [src/components/graph_query_executor.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/components/graph_query_executor.py)

## Where to go next

Another structured source is a relational database. Continue with [SQL RAG and Text-to-SQL](../sql-rag/).
