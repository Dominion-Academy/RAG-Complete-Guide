---
title: "Technology choices for production RAG: stores and tools"
description: "Choose embeddings, vector and relational stores, graph and search engines, web extraction, orchestration, safety and evaluation tools for production RAG."
---

A production RAG stack combines several roles. Each role has candidates with different operational costs; the main design task is matching tools to workload and keeping data synchronized between stores.

## Embeddings and stores

- **Embeddings:** match language and domain; MTEB/ruMTEB is a starting point, but test on your own queries. Dimensions affect storage and search cost (384 vs 1024 vs 3072), check context length, quantization and CPU/GPU needs. Local options include FastEmbed, sentence-transformers, Hugging Face Transformers, Ollama and Model2Vec; hosted APIs include OpenAI, Cohere, Jina and others.
- **Vector stores:** Qdrant for payload filters, sparse vectors, quantization and snapshots; pgvector when PostgreSQL is already the source of facts; Chroma for embedding in notebooks and demos; Milvus for large distributed deployments; FAISS as a library where the application manages text and metadata; Pinecone as a managed cloud service.
- **Relational stores:** PostgreSQL for transactions, ACL, JSONB and pgvector, and as the source of facts for SQL RAG; SQLite for local prototypes; MySQL or MariaDB when already present.
- **Graph stores:** Neo4j (Cypher, ACID), Memgraph (in-memory traversal, MAGE), ArangoDB (documents plus graph), Kuzu (embedded graph with Cypher); NetworkX is a library, not a database.
- **Search engines:** OpenSearch or Elasticsearch for BM25, aggregations and hybrid search; Meilisearch for lighter catalogs; Solr for classic full-text search.

A common combination is PostgreSQL, Qdrant, Memgraph and OpenSearch. Document which store is the source of truth for each field, how updates propagate and how access control is enforced across them.

## Web search, extraction and orchestration

- Separate web search (SearXNG, Serper, Tavily, TinyFish, Brave, Yandex Search API) from page extraction (httpx + BeautifulSoup, httpx + Trafilatura, Playwright, FireCrawl, Jina Reader, Crawl4AI). Have a fallback chain and check dates and citations.
- Orchestration runs index preparation as a DAG: Airflow suits scheduled night updates, Prefect lighter Python flows, Dagster asset-based pipelines with lineage and checks. A cron script is enough at a small scale.
- Safety tools: Presidio for PII masking, NeMo Guardrails or Guardrails AI for input/output checks, Promptfoo or Garak for injection and red-team tests.
- Monitoring and experiments: Prometheus with Grafana and Alertmanager for metrics and alerts; Grafana Loki, Elasticsearch/OpenSearch or cloud platforms for logs; MLflow, Langfuse, Phoenix, OpenLIT or Opik for LLM traces; MLflow, DeepEval, RAGAS or Promptfoo for evaluation experiments. Metrics, logs and traces need a shared request or trace id.

## Where to go next

Return to the [Production RAG overview](../), [Monitoring](../monitoring/), or [Evaluation](../../evaluation/).
