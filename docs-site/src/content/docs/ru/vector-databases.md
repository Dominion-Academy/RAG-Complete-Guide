---
title: "Векторные базы данных для RAG: FAISS, Qdrant, pgvector и другие"
description: "Сравниваем векторные базы из гида — FAISS, sqlite-vec, pgvector, Qdrant, Chroma и Milvus — и запускаем примеры для каждой."
---

Векторная база хранит эмбеддинги вместе с исходным текстом и полезной нагрузкой, а по вектору запроса находит ближайшие векторы. Для нескольких тысяч векторов достаточно полного перебора; для миллионов строят приблизительный индекс. **HNSW** — пример такого индекс-графа: он немного теряет в полноте поиска, но работает значительно быстрее.

## Какую базу выбрать

- **FAISS и sqlite-vec** работают внутри процесса, без сервера. FAISS подходит для локальных экспериментов с плоским индексом или HNSW; sqlite-vec удобен, когда данные уже лежат в SQLite и векторы нужно держать рядом с реляционными строками.
- **pgvector** — естественный выбор, когда PostgreSQL уже основная база и нужны SQL-запросы, транзакции и векторный поиск в одном месте.
- **Qdrant** — отдельная векторная база с фильтрацией по payload и поддержкой плотного, разреженного и гибридного поиска; в этом гиде она используется в гибридных и Fusion RAG-пайплайнах.
- **Chroma** даёт простой API коллекций для быстрых прототипов и работает в памяти или как сервер.
- **Milvus** рассчитан на большие коллекции и кластерные развёртывания, а Milvus Lite удобен для локальных экспериментов.

## Подготовка датасета

Все примеры раздела загружают одни и те же 1000 документов:

```bash
uv run python -m src.datasets.falcon_refined_web.load_dataset
```

Скрипт скачивает датасет `neural-bridge/rag-dataset-12000` с Hugging Face и сохраняет `src/datasets/falcon_refined_web/data.csv`. Если Hugging Face просит авторизацию, укажите `HF_TOKEN` в `.env`. Примеры ищут по запросу "What is the Berry Export Summary 2028 and what is its purpose?" и печатают пять лучших совпадений: оценку и первые 100 символов документа.

## Базы из репозитория

| База | Файлы примеров | Что нужно |
|---|---|---|
| FAISS | `faiss_example.py` (плоский индекс), `faiss_hnsw_example.py` (HNSW) | Работает внутри процесса, сервер не нужен |
| SQLite + sqlite-vec | `sqlite_vec_example.py` | SQLite в памяти с расширением `sqlite_vec`, сервер не нужен |
| PostgreSQL + pgvector | `pgvector_example.py`, `pgvector_hnsw_example.py` | `docker compose up -d postgres`, параметры подключения из `.env` (хост `localhost`, порт `5433`) |
| Qdrant | `qdrant_example.py` (в памяти), `qdrant_hnsw_example.py` (сервер) | `docker compose up -d qdrant`, сервер на `localhost:6333` |
| Chroma | `chroma_example.py` (в памяти), `chroma_advanced_example.py` (HTTP-клиент) | `docker compose up -d chromadb`, сервер на `localhost:8000` |
| Milvus | `milvus_example.py` (Milvus Lite, `./milvus.db`), `milvus_hnsw_example.py` (сервер) | Для серверного примера `docker compose up -d milvus`, адрес `localhost:19530`; веб-интерфейс Attu доступен на порту 3000, если его запустить |

Любой пример запускается из корня репозитория:

```bash
uv run python -m src.modules.vector_search.vector_databases.faiss_example
uv run python -m src.modules.vector_search.vector_databases.qdrant_example
uv run python -m src.modules.vector_search.vector_databases.pgvector_example
```

Замените имя модуля на нужный файл из таблицы. Примеры с сервером падают с ошибкой соединения, пока не запущен соответствующий Docker-сервис. Первый запуск также скачивает модель FastEmbed для построения эмбеддингов.

## Исходники

- [faiss_example.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/vector_search/vector_databases/faiss_example.py)
- [faiss_hnsw_example.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/vector_search/vector_databases/faiss_hnsw_example.py)
- [sqlite_vec_example.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/vector_search/vector_databases/sqlite_vec_example.py)
- [pgvector_example.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/vector_search/vector_databases/pgvector_example.py)
- [pgvector_hnsw_example.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/vector_search/vector_databases/pgvector_hnsw_example.py)
- [qdrant_example.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/vector_search/vector_databases/qdrant_example.py)
- [qdrant_hnsw_example.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/vector_search/vector_databases/qdrant_hnsw_example.py)
- [chroma_example.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/vector_search/vector_databases/chroma_example.py)
- [chroma_advanced_example.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/vector_search/vector_databases/chroma_advanced_example.py)
- [milvus_example.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/vector_search/vector_databases/milvus_example.py)
- [milvus_hnsw_example.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/vector_search/vector_databases/milvus_hnsw_example.py)
- [src/components/knowledge_storage.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/components/knowledge_storage.py)
- [src/datasets/falcon_refined_web/load_dataset.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/datasets/falcon_refined_web/load_dataset.py)

## Куда идти дальше

Качество поиска зависит и от того, как текст порезан перед эмбеддингом. Следующая тема — [разбиение текста на чанки](../text-splitting/).
