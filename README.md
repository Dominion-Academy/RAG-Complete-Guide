# RAG Complete Guide

English | [Русский](README.ru.md)

<img width="1210" height="333" alt="image" src="https://github.com/user-attachments/assets/b6ba1d7d-7888-4d1d-a4d1-4e1b8c70bfd8" />

An open, hands-on playbook for Retrieval-Augmented Generation (RAG) with runnable Python examples.

Read the full playbook online: https://dominion-academy.github.io/RAG-Complete-Guide/

## What is RAG?

Retrieval-Augmented Generation is a way to answer questions with a language model using documents the model was not trained on. The system finds relevant fragments in an external source, adds them to the prompt as context and asks the model to answer from that context. This playbook starts with a minimal n-gram retriever, then moves through embeddings, vector databases, evaluation, Graph RAG, SQL RAG, Web RAG and meta-architectures such as Adaptive, Corrective, Iterative, Agentic and Self-RAG.

Start with [What is RAG?](https://dominion-academy.github.io/RAG-Complete-Guide/what-is-rag/) or go straight to the [Quickstart](https://dominion-academy.github.io/RAG-Complete-Guide/quickstart/).

## Quick start

```bash
uv venv --python 3.12
uv sync
```

Copy `.env.example` to `.env` and fill in your own values. On Windows PowerShell:

```powershell
Copy-Item .env.example .env
```

On Linux or macOS:

```bash
cp .env.example .env
```

For the first example set `LLM_BASE_URL`, `LLM_MODEL` and `LLM_API_KEY` in `.env`, then run:

```bash
uv run python -m src.modules.first_rag.app -n 3 -k 2 --query "Почему спасатели не могут приблизиться к семи молодым Ки-Лир, впавшим в кататонию в заброшенной шахте?"
```

For examples with databases and search services start only the Docker service you need, for example:

```bash
docker compose up -d qdrant
```

## Course and code map

| Module | Topic | Course | Code examples |
|---|---|---|---|
| **1. Introduction** | First RAG with ngrams | [First RAG](https://dominion-academy.github.io/RAG-Complete-Guide/first-rag/) | [First RAG with ngrams](src/modules/first_rag/readme.md) |
| **2. Vector Based RAG** | BERT Embeddings | [Embeddings](https://dominion-academy.github.io/RAG-Complete-Guide/embeddings/) | [Transformers](src/modules/vector_search/bert_embeddings/transformers_usage.py), [Sentence Transformers](src/modules/vector_search/bert_embeddings/sentence_transformers_usage.py), [FastEmbed](src/modules/vector_search/bert_embeddings/fastembed_usage.py), [Ollama](src/modules/vector_search/bert_embeddings/ollama_usage.py) |
| | FAISS | [Vector databases](https://dominion-academy.github.io/RAG-Complete-Guide/vector-databases/) | [Simple Example](src/modules/vector_search/vector_databases/faiss_example.py), [HNSW Example](src/modules/vector_search/vector_databases/faiss_hnsw_example.py) |
| | SQLite + sqlite-vec | [Vector databases](https://dominion-academy.github.io/RAG-Complete-Guide/vector-databases/) | [Simple Example](src/modules/vector_search/vector_databases/sqlite_vec_example.py) |
| | PostgreSQL + pgvector | [Vector databases](https://dominion-academy.github.io/RAG-Complete-Guide/vector-databases/) | [Simple Example](src/modules/vector_search/vector_databases/pgvector_example.py), [HNSW Example](src/modules/vector_search/vector_databases/pgvector_hnsw_example.py) |
| | Qdrant | [Vector databases](https://dominion-academy.github.io/RAG-Complete-Guide/vector-databases/) | [Simple Example](src/modules/vector_search/vector_databases/qdrant_example.py), [HNSW Example](src/modules/vector_search/vector_databases/qdrant_hnsw_example.py) |
| | Chroma | [Vector databases](https://dominion-academy.github.io/RAG-Complete-Guide/vector-databases/) | [Simple Example](src/modules/vector_search/vector_databases/chroma_example.py), [Advanced Example](src/modules/vector_search/vector_databases/chroma_advanced_example.py) |
| | Milvus | [Vector databases](https://dominion-academy.github.io/RAG-Complete-Guide/vector-databases/) | [Simple Example](src/modules/vector_search/vector_databases/milvus_example.py), [HNSW Example](src/modules/vector_search/vector_databases/milvus_hnsw_example.py) |
| | Canonical RAG | [Canonical RAG](https://dominion-academy.github.io/RAG-Complete-Guide/canonical-rag/) | [Code](src/modules/vector_search/canonical_rag) |
| | Text Splitters | [Text splitting](https://dominion-academy.github.io/RAG-Complete-Guide/text-splitting/) | [By paragraph](src/modules/vector_search/text_spliiters_demo/split_by_paragraph_demo.py), [With overlap](src/modules/vector_search/text_spliiters_demo/split_by_chars_with_overlap_demo.py), [Recursive](src/modules/vector_search/text_spliiters_demo/recursive_split_demo.py) |
| | Pre-Retrieval | [Query rewriting](https://dominion-academy.github.io/RAG-Complete-Guide/pre-retrieval/) | [Multi Query Rewriting](src/modules/vector_search/pre_retrieval/multi_query_rewriting.py), [Step Back Prompting](src/modules/vector_search/pre_retrieval/step_back_prompting.py), [HyDE](src/modules/vector_search/pre_retrieval/hyde.py) |
| | Retrieval | [Retrieval](https://dominion-academy.github.io/RAG-Complete-Guide/retrieval/) | [BM25](src/modules/vector_search/retrieval/bm25_in_memory.py), [BM25 in Qdrant](src/modules/vector_search/retrieval/bm25_in_qdrant.py), [Hybrid Search](src/modules/vector_search/retrieval/hybrid_search.py), [SPLADE in Qdrant](src/modules/vector_search/retrieval/splade_in_qdrant.py), [Hybrid RAG in Qdrant Full Pipeline](src/modules/vector_search/retrieval/hybrid_rag_full_pipeline.py) |
| | Post-Retrieval | [Reranking](https://dominion-academy.github.io/RAG-Complete-Guide/reranking/) | [Fusion RAG in Qdrant Full Pipeline](src/modules/vector_search/post_retrieval/fusion_rag_full_pipeline.py) |
| | Prompting | [Canonical RAG](https://dominion-academy.github.io/RAG-Complete-Guide/canonical-rag/) | [Prompt](src/components/prompts.py) |
| | Metadata filtering | [Metadata](https://dominion-academy.github.io/RAG-Complete-Guide/metadata/) | [Metadata Extraction](src/modules/vector_search/extra/metadata_extraction.py), [Metadata Filtering](src/modules/vector_search/extra/metadata_filtering.py) |
| **3. Evaluation** | Simple RAG Pipeline | [Evaluation](https://dominion-academy.github.io/RAG-Complete-Guide/evaluation/) | [Simple RAG for Evaluation](src/modules/evaluation/rag_pipelines/simple.py) |
| | RAGAS | [Evaluation](https://dominion-academy.github.io/RAG-Complete-Guide/evaluation/) | [Dataset](src/modules/evaluation/ragas_evals/create_dataset.py), [Metrics](src/modules/evaluation/ragas_evals/estimate_context_precision.py), [Experiments](src/modules/evaluation/ragas_evals/first_experiment.py) |
| | DeepEval | [Evaluation](https://dominion-academy.github.io/RAG-Complete-Guide/evaluation/) | [First Test](src/modules/evaluation/deepeval_evals/test_first.py), [RAG Evaluation](src/modules/evaluation/deepeval_evals/rag_evaluation.py), [Golden Dataset](src/modules/evaluation/deepeval_evals/evaluate_golden_dataset.py), [Synthetic Dataset](src/modules/evaluation/deepeval_evals/generate_golden_dataset.py) |
| | MLflow | [Evaluation](https://dominion-academy.github.io/RAG-Complete-Guide/evaluation/) | [Golden Dataset](src/modules/evaluation/mlflow_experiments/create_dataset.py), [RAG Evaluation](src/modules/evaluation/mlflow_experiments/run_experiment.py), [Custom Metrics Evaluation](src/modules/evaluation/mlflow_experiments/run_with_custom_metrics.py) |
| **4. GraphRAG** | Neo4j | [Graph RAG](https://dominion-academy.github.io/RAG-Complete-Guide/graph-rag/) | [First Query](src/modules/graph_rag/neo4j_examples/first_query.py), [Schema Extraction](src/modules/graph_rag/neo4j_examples/schema_extraction.py), [GraphRAG Pipeline](src/modules/graph_rag/neo4j_examples/graphrag_pipeline.py), [Graph Knowledge Extration](src/modules/graph_rag/neo4j_examples/extract_graph_from_text.py) |
| | Memgraph | [Graph RAG](https://dominion-academy.github.io/RAG-Complete-Guide/graph-rag/) | [First Query](src/modules/graph_rag/memgraph_examples/first_query.py), [OGM](src/modules/graph_rag/memgraph_examples/ogm.py), [Query Building](src/modules/graph_rag/memgraph_examples/query_building.py) |
| **5. SQL RAG** | Text2SQL | [SQL RAG](https://dominion-academy.github.io/RAG-Complete-Guide/sql-rag/) | [Simple SQl-RAG](src/modules/sql_based/simple_sql_rag.py), [Semantic SQl-RAG](src/modules/sql_based/semantic_sql_rag.py) |
| **6. Web RAG** | Components | [Web RAG](https://dominion-academy.github.io/RAG-Complete-Guide/web-rag/) | [Search Planner](src/modules/web_based/search_planner.py), [Content Extractors](src/modules/web_based/compare_extractors.py), [Page Fetchers](src/modules/web_based/demo_fetchers.py), [Web Loaders](src/modules/web_based/demo_loaders.py), [Playwright](src/modules/web_based/demo_playwright.py), [Chunk Rerank](src/modules/web_based/chunk_rerank.py) |
| | Pipeline | [Web RAG](https://dominion-academy.github.io/RAG-Complete-Guide/web-rag/) | [Snippet Web RAG](src/modules/web_based/snippet_web_rag.py), [Web RAG](src/modules/web_based/web_rag.py), [Release Radar](src/modules/web_based/release_radar.py) |
| **7. Meta-architectures** | Demo | [Meta-architectures](https://dominion-academy.github.io/RAG-Complete-Guide/meta-architectures/) | [All Data in Context](src/modules/meta_architectures/all_data_in_context.py), [Adaptive RAG](src/modules/meta_architectures/adaptive_rag.py), [Corrective RAG](src/modules/meta_architectures/corrective_rag.py), [Iterative RAG](src/modules/meta_architectures/iterative_rag.py), [Agentic RAG](src/modules/meta_architectures/agentic_rag.py), [Self-RAG](src/modules/meta_architectures/self_rag.py) |

## Scripts

### Linters

```bash
uv run ruff format src && uv run ruff check --fix src
```
