---
title: "Переранжирование и Fusion RAG"
description: "Как реранкеры переупорядочивают найденные чанки, что добавляет Fusion RAG и как запустить пайплайн Fusion RAG с Qdrant."
---

Поиск рассчитан на скорость: он сравнивает сотни или тысячи кандидатов и возвращает короткий список. Реранкер смотрит на запрос и каждый кандидат вместе и точнее оценивает их релевантность. Он медленнее на документ, поэтому работает только с коротким списком после поиска.

## Две идеи из репозитория

- **Кросс-энкодер.** `FastEmbedReranker` из `src/components/rerankers.py` оборачивает `TextCrossEncoder` с моделью `Xenova/ms-marco-MiniLM-L-6-v2`. Он берёт документы из одного или нескольких списков, убирает дубликаты, оценивает каждый документ относительно запроса и возвращает top-`k`.
- **Reciprocal Rank Fusion.** `RRFReranker` объединяет несколько ранжированных списков без нейросети: документ получает сумму `1 / (rank + k)` при `k = 60` по тем спискам, где он встретился. Документы, которые высоко стоят в нескольких списках, поднимаются наверх.
- **Fusion RAG.** `QdrantFusionRAG` из `src/architectures/fusion_rag.py` строит и плотный вектор FastEmbed, и разреженный SPLADE, делает два prefetch-запроса в Qdrant и объединяет их через `FusionQuery(fusion=Fusion.DBSF)`. Демо `fusion_rag_full_pipeline.py` режет 100 текстов датасета рекурсивно (`max_chars=1024`, `overlap=256`), сохраняет их в `fusion_documents_full` и просит LLM ответить по найденному контексту.

## Запуск Fusion RAG

Подготовьте датасет, запустите Qdrant и заполните `.env`:

```bash
uv run python -m src.datasets.falcon_refined_web.load_dataset
docker compose up -d qdrant
uv run python -m src.modules.vector_search.post_retrieval.fusion_rag_full_pipeline
```

Демо требует `LLM_BASE_URL`, `LLM_MODEL` и `LLM_API_KEY` в `.env`. Оно печатает `Answer:` с ответом модели и число входных и выходных токенов. Первый запуск также скачивает плотную модель и SPLADE. `FastEmbedReranker` и `RRFReranker` — компоненты для собственных пайплайнов; в демо репозитория используется напрямую архитектура Fusion RAG.

## Исходники

- [fusion_rag_full_pipeline.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/vector_search/post_retrieval/fusion_rag_full_pipeline.py)
- [src/architectures/fusion_rag.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/architectures/fusion_rag.py)
- [src/components/rerankers.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/components/rerankers.py)
- [src/components/knowledge_storage.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/components/knowledge_storage.py)

## Куда идти дальше

Сузить поиск можно и по структурированным полям. Читайте о [метаданных и фильтрации](../metadata/).
