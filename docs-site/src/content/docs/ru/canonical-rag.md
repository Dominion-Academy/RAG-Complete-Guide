---
title: "Канонический RAG: полный пайплайн на Python"
description: "Полный RAG-пайплайн: загрузка документов, нарезка на чанки, эмбеддинги, хранение в Qdrant, поиск контекста и ответ языковой модели."
---

Эта страница собирает детали в один RAG-пайплайн. Он читает тексты из датасета, режет их на чанки, считает эмбеддинги, складывает векторы в Qdrant, находит три ближайших чанка под вопрос и передаёт их языковой модели.

## Как устроен пайплайн

```mermaid
flowchart LR
  D["Документы"] --> S["split_by_words"]
  S --> E["FastEmbed"]
  E --> Q["Коллекция Qdrant"]
  U["Вопрос"] --> R["SimpleRetriever"]
  Q --> R
  R --> P["Контекст в промпте"]
  P --> L["LLM"]
  L --> A["Ответ"]
```

1. `load.py` берёт первые 100 текстов из `falcon_refined_web/data.csv`, делит каждый через `split_by_words` и превращает чанки в объекты `Document` с номером документа и номером чанка.
2. `QdrantCollectionKnowledgeStorage` считает эмбеддинги через `FastEmbedEmbeddingsModel` и сохраняет их в коллекцию `canonical_rag_documents`.
3. `run.py` подключается к той же коллекции, достаёт `TOP_K = 3` чанка под вопрос "What is the Berry Export Summary 2028 and what is its purpose?" и собирает системный и пользовательский промпты.
4. Модель получает вопрос и найденный контекст и отвечает по-английски.

## Запуск

Подготовьте датасет и запустите Qdrant:

```bash
uv run python -m src.datasets.falcon_refined_web.load_dataset
docker compose up -d qdrant
```

Загрузите документы в Qdrant:

```bash
uv run python -m src.modules.vector_search.canonical_rag.load
```

Скрипт печатает `Готово`, когда все чанки сохранены. Теперь выполните запрос:

```bash
uv run python -m src.modules.vector_search.canonical_rag.run
```

Для запуска нужны `LLM_BASE_URL`, `LLM_MODEL` и `LLM_API_KEY` в `.env`, а также работающий Qdrant на `localhost:6333`. Скрипт печатает найденные чанки, затем `Answer:` с ответом модели и число токенов. Ожидаемый ответ из README модуля — краткое содержание Berry Export Summary 2028; точные формулировки зависят от модели.

## Исходники

- [load.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/vector_search/canonical_rag/load.py)
- [run.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/vector_search/canonical_rag/run.py)
- [readme.md](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/vector_search/canonical_rag/readme.md)
- [src/components/knowledge_storage.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/components/knowledge_storage.py)
- [src/components/text_splitters.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/components/text_splitters.py)
- [src/components/embeddings.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/components/embeddings.py)
- [src/components/llm.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/components/llm.py)
- [src/components/prompts.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/components/prompts.py)

## Куда идти дальше

Базовый пайплайн всегда ищет лучшие чанки по исходному запросу. Улучшить поиск помогает [подготовка запроса](../pre-retrieval/).
