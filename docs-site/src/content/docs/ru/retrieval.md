---
title: "Поиск для RAG: BM25, гибридный поиск и SPLADE"
description: "Сравниваем лексический BM25, разреженный SPLADE и гибридный поиск по плотным и разреженным векторам, запускаем примеры в Qdrant."
---

Поиск находит документы, релевантные запросу. Лексические методы сопоставляют слова, семантические сравнивают смысл, гибридные объединяют оба подхода. В разделе показаны каждый вариант и команды запуска.

## Лексический и разреженный поиск

**BM25** ранжирует документы по частоте термина и обратной частоте документа. Нейросеть не нужна; метод хорошо работает с точными названиями, терминами и редкими словами. Пример в памяти использует `rank_bm25.BM25Okapi` на маленьком списке из пяти аннотаций статей, приводит слова к нижнему регистру, применяет стеммер Портера и ищет по запросу "BERT transformer understanding":

```bash
uv run python -m src.modules.vector_search.retrieval.bm25_in_memory
```

Скрипт печатает оценки всех документов и два лучших текста. Лучший результат — обзор про трансформеры; второй результат напоминает, что лексические оценки неидеальны.

**BM25 в Qdrant** использует `FastEmbedSparseEmbeddingsModel`, сохраняет разреженные BM25-векторы в коллекцию `sparse_documents` и возвращает три лучших чанка. Нужны подготовленный датасет (`falcon_refined_web/data.csv`) и запущенный сервис Qdrant.

**SPLADE** — обученное разреженное представление: модель предсказывает веса слов, включая связанные слова, которых в тексте нет. Пример использует `prithivida/Splade_PP_en_v1`, складывает векторы в коллекцию `splade_documents` и возвращает три лучших результата.

**Гибридный поиск** хранит и плотный вектор FastEmbed, и разреженный BM25-вектор в коллекции `hybrid_documents`, ищет по обоим пространствам и печатает объединённые совпадения из обоих поисков (текущая реализация не удаляет дубликаты). Полный пайплайн идёт дальше: `hybrid_rag_full_pipeline.py` режет тексты рекурсивно, использует SPLADE и плотные эмбеддинги и вызывает `QdrantHybridRAG.generate()`, чтобы получить ответ через LLM.

Запуск примеров из корня репозитория:

```bash
uv run python -m src.modules.vector_search.retrieval.bm25_in_memory
uv run python -m src.modules.vector_search.retrieval.bm25_in_qdrant
uv run python -m src.modules.vector_search.retrieval.splade_in_qdrant
uv run python -m src.modules.vector_search.retrieval.hybrid_search
uv run python -m src.modules.vector_search.retrieval.hybrid_rag_full_pipeline
```

Примерам с Qdrant нужны `uv run python -m src.datasets.falcon_refined_web.load_dataset` и `docker compose up -d qdrant`. Полному гибридному пайплайну также нужны `LLM_BASE_URL`, `LLM_MODEL` и `LLM_API_KEY` в `.env`; он печатает `Answer:` и число токенов. При первом запуске скачиваются модели FastEmbed и SPLADE.

## Исходники

- [bm25_in_memory.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/vector_search/retrieval/bm25_in_memory.py)
- [bm25_in_qdrant.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/vector_search/retrieval/bm25_in_qdrant.py)
- [splade_in_qdrant.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/vector_search/retrieval/splade_in_qdrant.py)
- [hybrid_search.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/vector_search/retrieval/hybrid_search.py)
- [hybrid_rag_full_pipeline.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/vector_search/retrieval/hybrid_rag_full_pipeline.py)
- [src/architectures/hybrid_rag.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/architectures/hybrid_rag.py)
- [src/components/embeddings.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/components/embeddings.py)

## Куда идти дальше

Когда поиск вернул кандидатов, реранкер может упорядочить их точнее по релевантности. Читайте о [переранжировании и Fusion RAG](../reranking/).
