---
title: "Векторные базы для RAG: FAISS, Qdrant, pgvector и другие"
description: "Сравниваем векторные базы из курса — FAISS, sqlite-vec, pgvector, Qdrant, Chroma и Milvus — и запускаем примеры для каждой."
---

Векторная база данных (vector database) хранит эмбеддинги вместе с исходным текстом и полями payload, а по вектору запроса находит ближайшие векторы. Поверх модели эмбеддингов она добавляет постоянное хранение, обновление, фильтры по метаданным и приблизительный индекс.

## Как ускоряется поиск

Если в коллекции `N` векторов размерности `d`, полный перебор считает близость для каждого вектора: `O(N*d)` операций на запрос. Для нескольких тысяч векторов это быстро, для миллионов — слишком медленно. Приблизительный поиск (ANN) жертвует небольшой частью полноты выдачи ради скорости:

- **IVF (inverted file index)** делит векторы на кластеры через k-means, хранит центроид каждого кластера и проверяет только `p` ближайших кластеров. Сложность падает с `O(N*d)` до `O(k*d + p*(N/k)*d)`; маленькое `p` ускоряет поиск, но может пропустить соседей.
- **HNSW** строит многоуровневый граф. Поиск начинается на разреженном верхнем уровне и спускается к плотному нижнему, просматривая до `M` соседей у вершины и удерживая `ef` кандидатов. Параметры `M` и `ef` задают компромисс между полнотой, памятью и временем ответа.
- **Flat**-индексы обходятся без графа и сравнивают все векторы. Они дают точный результат и подходят для небольших коллекций.

Для единичных векторов L2-расстояние и косинусная близость упорядочивают документы одинаково: `L2(A, B)^2 = 2 * (1 - cos(A, B))`. Если один раз нормализовать векторы, можно использовать скалярное произведение или L2 без изменения порядка выдачи. FastEmbed возвращает нормализованные векторы, поэтому в примерах Qdrant стоит `Distance.DOT`.

## Какую базу выбрать

- **FAISS и sqlite-vec** работают внутри процесса, без сервера. FAISS подходит для локальных экспериментов с плоским индексом или HNSW и GPU-батчей; sqlite-vec удобен, когда данные уже лежат в SQLite и векторы нужно держать рядом с реляционными строками.
- **pgvector** — естественный выбор, когда PostgreSQL уже основная база и нужны SQL-запросы, транзакции и векторный поиск в одном месте.
- **Qdrant** — отдельная векторная база с фильтрацией по payload и поддержкой плотных, разреженных и именованных векторов; в этом курсе она используется в гибридных и Fusion RAG-пайплайнах.
- **Chroma** даёт простой API коллекций для быстрых прототипов и работает в памяти или как сервер.
- **Milvus** рассчитан на большие коллекции и кластерные развёртывания, а Milvus Lite удобен для локальных экспериментов.

## Подготовка датасета

Все примеры раздела читают первые 1000 текстов из `falcon_refined_web/data.csv`:

```bash
uv run python -m src.datasets.falcon_refined_web.load_dataset
```

Скрипт скачивает датасет `neural-bridge/rag-dataset-12000` из 12 000 документов с Hugging Face и сохраняет `src/datasets/falcon_refined_web/data.csv`. Если Hugging Face просит авторизацию, укажите `HF_TOKEN` в `.env`. Примеры ищут по запросу "What is the Berry Export Summary 2028 and what is its purpose?" и печатают пять лучших совпадений: оценку или расстояние и первые 100 символов документа.

## Базы из репозитория

| База | Файлы примеров | Что нужно |
|---|---|---|
| FAISS | `faiss_example.py` (плоский индекс), `faiss_hnsw_example.py` (HNSW) | Работает внутри процесса, сервер не нужен |
| SQLite + sqlite-vec | `sqlite_vec_example.py` | SQLite в памяти с расширением `sqlite_vec`, сервер не нужен |
| PostgreSQL + pgvector | `pgvector_example.py`, `pgvector_hnsw_example.py` | `docker compose up -d postgres`, параметры подключения из `.env` (хост `localhost`, порт `5433`) |
| Qdrant | `qdrant_example.py` (в памяти), `qdrant_hnsw_example.py` (сервер) | `docker compose up -d qdrant`, сервер на `localhost:6333` |
| Chroma | `chroma_example.py` (в памяти), `chroma_advanced_example.py` (HTTP-клиент) | `docker compose up -d chromadb`, сервер на `localhost:8000` |
| Milvus | `milvus_example.py` (Milvus Lite, `./milvus.db`), `milvus_hnsw_example.py` (сервер) | Для серверного примера `docker compose up -d milvus`, адрес `localhost:19530`; веб-интерфейс Attu доступен на порту 3000, если его запустить |

Что важно знать о каждой базе:

- **FAISS** — библиотека, а не база данных: у неё нет метаданных, REST API и транзакций, а связь вектора с документом приложение хранит само. Если `k` больше числа векторов, на пустых местах вернётся `-1`.
- **sqlite-vec** хранит векторы в виртуальной таблице SQLite и умеет только точный перебор; фильтрация по метаданным — обычный SQL с JOIN. Подходит для локальных, настольных и мобильных приложений до нескольких сотен тысяч векторов.
- **pgvector** добавляет в PostgreSQL колонки `vector` и `halfvec` и индексы IVFFlat и HNSW. Колонка `vector` вмещает до 2000 измерений, `halfvec` — до 4000; HNSW требует RAM, GPU-поиска нет, зато транзакции и SQL-связи доступны сразу.
- **Qdrant** работает в памяти для ноутбуков или сервером с панелью на `localhost:6333/dashboard`. Фильтры применяются до векторного поиска, плотные и разреженные векторы можно хранить в одной коллекции, а удаление мягкое: точка исчезает после фоновой оптимизации. Векторный поиск идёт на CPU.
- **Chroma** даёт небольшой API коллекций и индексы HNSW, поддерживает фильтры по метаданным и документу. Ограничения: 4096 измерений, документ до 16 КБ и id до 128 байт; для коллекций на миллионы векторов она подходит меньше, чем для прототипов.
- **Milvus** разделяет хранение и вычисления и поддерживает индексы FLAT, IVF, HNSW, DiskANN и GPU. Перед поиском серверную коллекцию нужно загрузить через `load_collection`, а само развёртывание тяжелее остальных вариантов.

```python
from qdrant_client import QdrantClient

local_client = QdrantClient(":memory:")
server_client = QdrantClient(url="http://localhost:6333")
```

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
