# RAG Complete Guide

[English](README.md) | Русский

<img width="1210" height="333" alt="image" src="https://github.com/user-attachments/assets/b6ba1d7d-7888-4d1d-a4d1-4e1b8c70bfd8" />

Открытый практический курс по Retrieval-Augmented Generation (RAG) с запускаемыми примерами на Python.

Полная версия курса: https://dominion-academy.github.io/RAG-Complete-Guide/ru/

## Что такое RAG?

Retrieval-Augmented Generation — способ отвечать на вопросы с помощью языковой модели по документам, на которых она не обучалась. Система находит подходящие фрагменты во внешнем источнике, добавляет их в промпт как контекст и просит модель ответить по этому контексту. Курс начинается с минимального поиска по n-граммам, а затем разбирает эмбеддинги, векторные базы, оценку качества, Graph RAG, SQL RAG, Web RAG и мета-архитектуры: Adaptive, Corrective, Iterative, Agentic и Self-RAG.

Начните с [что такое RAG](https://dominion-academy.github.io/RAG-Complete-Guide/ru/what-is-rag/) или сразу переходите к [быстрому старту](https://dominion-academy.github.io/RAG-Complete-Guide/ru/quickstart/).

## Быстрый старт

```bash
uv venv --python 3.12
uv sync
```

Скопируйте `.env.example` в `.env` и заполните своими значениями. В Windows PowerShell:

```powershell
Copy-Item .env.example .env
```

В Linux или macOS:

```bash
cp .env.example .env
```

Для первого примера укажите `LLM_BASE_URL`, `LLM_MODEL` и `LLM_API_KEY` в `.env` и запустите:

```bash
uv run python -m src.modules.first_rag.app -n 3 -k 2 --query "Почему спасатели не могут приблизиться к семи молодым Ки-Лир, впавшим в кататонию в заброшенной шахте?"
```

Для примеров с базами и поисковыми сервисами запускайте только нужный Docker-сервис, например:

```bash
docker compose up -d qdrant
```

## Карта курса и кода

| Модуль | Тема | Курс | Примеры кода |
|---|---|---|---|
| **1. Введение** | Первый RAG на n-граммах | [Первый RAG](https://dominion-academy.github.io/RAG-Complete-Guide/ru/first-rag/) | [Первый RAG на n-граммах](src/modules/first_rag/readme.md) |
| **2. Векторный RAG** | Эмбеддинги BERT | [Эмбеддинги](https://dominion-academy.github.io/RAG-Complete-Guide/ru/embeddings/) | [Transformers](src/modules/vector_search/bert_embeddings/transformers_usage.py), [Sentence Transformers](src/modules/vector_search/bert_embeddings/sentence_transformers_usage.py), [FastEmbed](src/modules/vector_search/bert_embeddings/fastembed_usage.py), [Ollama](src/modules/vector_search/bert_embeddings/ollama_usage.py) |
| | FAISS | [Векторные базы](https://dominion-academy.github.io/RAG-Complete-Guide/ru/vector-databases/) | [Простой пример](src/modules/vector_search/vector_databases/faiss_example.py), [Пример HNSW](src/modules/vector_search/vector_databases/faiss_hnsw_example.py) |
| | SQLite + sqlite-vec | [Векторные базы](https://dominion-academy.github.io/RAG-Complete-Guide/ru/vector-databases/) | [Простой пример](src/modules/vector_search/vector_databases/sqlite_vec_example.py) |
| | PostgreSQL + pgvector | [Векторные базы](https://dominion-academy.github.io/RAG-Complete-Guide/ru/vector-databases/) | [Простой пример](src/modules/vector_search/vector_databases/pgvector_example.py), [Пример HNSW](src/modules/vector_search/vector_databases/pgvector_hnsw_example.py) |
| | Qdrant | [Векторные базы](https://dominion-academy.github.io/RAG-Complete-Guide/ru/vector-databases/) | [Простой пример](src/modules/vector_search/vector_databases/qdrant_example.py), [Пример HNSW](src/modules/vector_search/vector_databases/qdrant_hnsw_example.py) |
| | Chroma | [Векторные базы](https://dominion-academy.github.io/RAG-Complete-Guide/ru/vector-databases/) | [Простой пример](src/modules/vector_search/vector_databases/chroma_example.py), [Продвинутый пример](src/modules/vector_search/vector_databases/chroma_advanced_example.py) |
| | Milvus | [Векторные базы](https://dominion-academy.github.io/RAG-Complete-Guide/ru/vector-databases/) | [Простой пример](src/modules/vector_search/vector_databases/milvus_example.py), [Пример HNSW](src/modules/vector_search/vector_databases/milvus_hnsw_example.py) |
| | Канонический RAG | [Канонический RAG](https://dominion-academy.github.io/RAG-Complete-Guide/ru/canonical-rag/) | [Код](src/modules/vector_search/canonical_rag) |
| | Разбиение текста | [Разбиение на чанки](https://dominion-academy.github.io/RAG-Complete-Guide/ru/text-splitting/) | [По абзацам](src/modules/vector_search/text_spliiters_demo/split_by_paragraph_demo.py), [С перекрытием](src/modules/vector_search/text_spliiters_demo/split_by_chars_with_overlap_demo.py), [Рекурсивное](src/modules/vector_search/text_spliiters_demo/recursive_split_demo.py) |
| | Pre-Retrieval | [Подготовка запроса](https://dominion-academy.github.io/RAG-Complete-Guide/ru/pre-retrieval/) | [Multi Query Rewriting](src/modules/vector_search/pre_retrieval/multi_query_rewriting.py), [Step Back Prompting](src/modules/vector_search/pre_retrieval/step_back_prompting.py), [HyDE](src/modules/vector_search/pre_retrieval/hyde.py) |
| | Поиск | [Поиск](https://dominion-academy.github.io/RAG-Complete-Guide/ru/retrieval/) | [BM25](src/modules/vector_search/retrieval/bm25_in_memory.py), [BM25 в Qdrant](src/modules/vector_search/retrieval/bm25_in_qdrant.py), [Гибридный поиск](src/modules/vector_search/retrieval/hybrid_search.py), [SPLADE в Qdrant](src/modules/vector_search/retrieval/splade_in_qdrant.py), [Полный гибридный пайплайн](src/modules/vector_search/retrieval/hybrid_rag_full_pipeline.py) |
| | Post-Retrieval | [Переранжирование](https://dominion-academy.github.io/RAG-Complete-Guide/ru/reranking/) | [Fusion RAG: полный пайплайн](src/modules/vector_search/post_retrieval/fusion_rag_full_pipeline.py) |
| | Промптинг | [Канонический RAG](https://dominion-academy.github.io/RAG-Complete-Guide/ru/canonical-rag/) | [Промпт](src/components/prompts.py) |
| | Фильтрация метаданных | [Метаданные](https://dominion-academy.github.io/RAG-Complete-Guide/ru/metadata/) | [Извлечение метаданных](src/modules/vector_search/extra/metadata_extraction.py), [Фильтрация метаданных](src/modules/vector_search/extra/metadata_filtering.py) |
| **3. Оценка** | Простой RAG-пайплайн | [Оценка качества](https://dominion-academy.github.io/RAG-Complete-Guide/ru/evaluation/) | [Simple RAG для оценки](src/modules/evaluation/rag_pipelines/simple.py) |
| | RAGAS | [Оценка качества](https://dominion-academy.github.io/RAG-Complete-Guide/ru/evaluation/) | [Датасет](src/modules/evaluation/ragas_evals/create_dataset.py), [Метрики](src/modules/evaluation/ragas_evals/estimate_context_precision.py), [Эксперименты](src/modules/evaluation/ragas_evals/first_experiment.py) |
| | DeepEval | [Оценка качества](https://dominion-academy.github.io/RAG-Complete-Guide/ru/evaluation/) | [Первый тест](src/modules/evaluation/deepeval_evals/test_first.py), [Оценка RAG](src/modules/evaluation/deepeval_evals/rag_evaluation.py), [Golden-датасет](src/modules/evaluation/deepeval_evals/evaluate_golden_dataset.py), [Synthetic-датасет](src/modules/evaluation/deepeval_evals/generate_golden_dataset.py) |
| | MLflow | [Оценка качества](https://dominion-academy.github.io/RAG-Complete-Guide/ru/evaluation/) | [Golden-датасет](src/modules/evaluation/mlflow_experiments/create_dataset.py), [Оценка RAG](src/modules/evaluation/mlflow_experiments/run_experiment.py), [Свои метрики](src/modules/evaluation/mlflow_experiments/run_with_custom_metrics.py) |
| **4. GraphRAG** | Neo4j | [Graph RAG](https://dominion-academy.github.io/RAG-Complete-Guide/ru/graph-rag/) | [Первый запрос](src/modules/graph_rag/neo4j_examples/first_query.py), [Извлечение схемы](src/modules/graph_rag/neo4j_examples/schema_extraction.py), [GraphRAG Pipeline](src/modules/graph_rag/neo4j_examples/graphrag_pipeline.py), [Извлечение графа из текста](src/modules/graph_rag/neo4j_examples/extract_graph_from_text.py) |
| | Memgraph | [Graph RAG](https://dominion-academy.github.io/RAG-Complete-Guide/ru/graph-rag/) | [Первый запрос](src/modules/graph_rag/memgraph_examples/first_query.py), [OGM](src/modules/graph_rag/memgraph_examples/ogm.py), [Построение запросов](src/modules/graph_rag/memgraph_examples/query_building.py) |
| **5. SQL RAG** | Text2SQL | [SQL RAG](https://dominion-academy.github.io/RAG-Complete-Guide/ru/sql-rag/) | [Простой SQL-RAG](src/modules/sql_based/simple_sql_rag.py), [Семантический SQL-RAG](src/modules/sql_based/semantic_sql_rag.py) |
| **6. Web RAG** | Компоненты | [Web RAG](https://dominion-academy.github.io/RAG-Complete-Guide/ru/web-rag/) | [Планировщик поиска](src/modules/web_based/search_planner.py), [Извлечение контента](src/modules/web_based/compare_extractors.py), [Загрузчики страниц](src/modules/web_based/demo_fetchers.py), [Веб-загрузчики](src/modules/web_based/demo_loaders.py), [Playwright](src/modules/web_based/demo_playwright.py), [Ранжирование чанков](src/modules/web_based/chunk_rerank.py) |
| | Пайплайны | [Web RAG](https://dominion-academy.github.io/RAG-Complete-Guide/ru/web-rag/) | [Snippet Web RAG](src/modules/web_based/snippet_web_rag.py), [Web RAG](src/modules/web_based/web_rag.py), [Release Radar](src/modules/web_based/release_radar.py) |
| **7. Мета-архитектуры** | Демо | [Мета-архитектуры](https://dominion-academy.github.io/RAG-Complete-Guide/ru/meta-architectures/) | [All Data in Context](src/modules/meta_architectures/all_data_in_context.py), [Adaptive RAG](src/modules/meta_architectures/adaptive_rag.py), [Corrective RAG](src/modules/meta_architectures/corrective_rag.py), [Iterative RAG](src/modules/meta_architectures/iterative_rag.py), [Agentic RAG](src/modules/meta_architectures/agentic_rag.py), [Self-RAG](src/modules/meta_architectures/self_rag.py) |

## Скрипты

### Линтеры

```bash
uv run ruff format src && uv run ruff check --fix src
```
