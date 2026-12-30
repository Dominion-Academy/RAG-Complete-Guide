---
title: "Advanced Graph RAG: Microsoft GraphRAG, DRIFT and LightRAG"
description: "Compare advanced Graph RAG approaches: Microsoft GraphRAG graph building and local or global search, DRIFT, LazyGraphRAG and LightRAG with their trade-offs."
---

The repository implements a compact Text2Cypher pipeline. Larger systems precompute graph summaries and choose between several search modes:

- **Microsoft GraphRAG** has an LLM build a knowledge graph from chunks: extract entities and relationships with descriptions, merge duplicate descriptions, find communities (Louvain or hierarchically Leiden) and summarize each community. Chunks are used as input for extraction rather than for vector search; an extra self-reflection pass improves extraction.
  - **Local search** finds entity descriptions by semantic search, walks one or two hops to neighbouring entities and adds relationships, community summaries and source chunks. It fits questions about a specific entity.
  - **Global search** runs map-reduce over community summaries: the LLM analyses each summary in parallel and returns an intermediate answer with an importance score, then the important points are combined into a final answer. It fits questions about themes or risks across the whole corpus.
  - A router or classifier chooses the search mode for each question.
- **DRIFT (Dynamic Reasoning and Inference with Flexible Traversal)** combines breadth and depth. Community summaries give an initial answer and a list of follow-up questions; local search answers each follow-up and may generate more; the results are aggregated. It helps with analytical questions but costs more time and LLM calls than local search.
- **LazyGraphRAG** moves LLM work from indexing to query time. A cheap graph of concepts and their co-occurrence is built with NLP methods, chunks are embedded, and the query selects communities and chunks within a token budget. Indexing is cheaper per update while queries are heavier; it fits frequently changing corpora and one-off research questions.
- **LightRAG** keeps the graph but drops community summaries. Entities and relationships get short profiles; the query extracts low-level keywords for entities and high-level keywords for relations and themes, expands the found nodes with neighbours and supplies the source chunks. New documents are added without rebuilding communities, but questions over the whole corpus are weaker than global search.

| Mode | Works on | Best for | Weakness |
|---|---|---|---|
| Local search | Entities, relationships and chunks around matching nodes | Questions about a specific entity | Wide corpus-level questions |
| Global search | Community summaries, map-reduce | Themes and trends across the corpus | Expensive and less detailed |
| DRIFT | Community summaries plus iterative local search | Analytical questions that need breadth and details | Slow, many LLM calls |

A local search in a graph database can start from an entity vector index and then traverse relationships with Cypher; the exact operators depend on the database version. LazyGraphRAG and LightRAG trade indexing cost and global overview differently, so choose by corpus size, update frequency and the kinds of questions users ask.

## Where to go next

Return to the [Graph RAG overview](../), compare with [Neo4j and Cypher](../neo4j/), or continue to [SQL RAG](../../sql-rag/).
