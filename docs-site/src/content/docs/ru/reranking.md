---
title: "Переранжирование и Fusion RAG: точный порядок кандидатов"
description: "Как кросс-энкодеры переупорядочивают найденные чанки, чем отличаются RRF и DBSF, что добавляет Fusion RAG и как запустить пайплайн с Qdrant."
---

Поиск рассчитан на скорость: он сравнивает сотни или тысячи кандидатов и возвращает короткий список. Реранкер (reranker) смотрит на запрос и каждый кандидат вместе и точнее оценивает их релевантность. Он медленнее на документ, поэтому работает только с коротким списком после поиска.

## Би-энкодеры и кросс-энкодеры

Модель эмбеддингов — **би-энкодер** (bi-encoder): она кодирует запрос и каждый документ по отдельности, поэтому векторы документов можно посчитать один раз и переиспользовать. **Кросс-энкодер** (cross-encoder) получает запрос и один документ вместе за один вызов модели и возвращает оценку релевантности. Он видит взаимодействие токенов запроса и документа и ранжирует точнее, но не может заранее посчитать векторы и работает намного медленнее на пару.

`FastEmbedReranker` из `src/components/rerankers.py` оборачивает `TextCrossEncoder` с моделью `Xenova/ms-marco-MiniLM-L-6-v2`. Он берёт документы из одного или нескольких списков, убирает дубликаты, оценивает каждый документ относительно запроса и возвращает top-`k`.

## Объединение ранжированных списков

Когда несколько поисковиков возвращают кандидатов, их оценки живут в разных шкалах, и складывать их напрямую нельзя. Два простых алгоритма объединяют списки по рангу или распределению:

- **Reciprocal Rank Fusion (RRF)** объединяет несколько списков без нейросети. Документ получает сумму `1 / (rank + k)` при `k = 60` по тем спискам, где он встретился; в коде для нумерации с нуля используется `rank + 1 + 60`. Документы, которые высоко стоят в нескольких списках, поднимаются наверх. RRF не требует калибровки оценок и устойчив к ошибкам в нижней части списков.
- **Distribution-Based Score Fusion (DBSF)** нормирует оценки каждого списка через среднее `μ` и стандартное отклонение `σ`: `(score - μ) / σ`, ограничивает результат диапазоном `[-3, 3]` против выбросов и суммирует нормированные оценки документа. В отличие от RRF, DBSF учитывает, насколько оценка выделяется на фоне своего списка. В Qdrant обе фузии встроены в `FusionQuery`.

В репозитории есть `RRFReranker` для любого списка `Document`. У `FastEmbedReranker` такой же интерфейс `rerank(query, *document_groups, top_k=...)`, а модель кросс-энкодера скачивается при первом использовании:

```python
from src.components.rerankers import FastEmbedReranker, RRFReranker

# dense_documents и sparse_documents пришли из двух поисковиков
reranked = FastEmbedReranker().rerank(query, dense_documents, sparse_documents, top_k=5)
fused = RRFReranker(k=60).rerank(query, dense_documents, sparse_documents, top_k=5)
```

## Fusion RAG

`QdrantFusionRAG` из `src/architectures/fusion_rag.py` строит и плотный вектор FastEmbed, и разреженный SPLADE, делает два prefetch-запроса в Qdrant (по `limit=top_k` каждый) и объединяет их через `FusionQuery(fusion=Fusion.DBSF)`. Демо `fusion_rag_full_pipeline.py` берёт первые 100 текстов датасета, режет их рекурсивно (`max_chars=1024`, `overlap=256`), сохраняет в `fusion_documents_full` и просит LLM ответить по трём лучшим объединённым чанкам.

```mermaid
flowchart LR
  Q["Запрос"] --> D["Плотный вектор"]
  Q --> S["Разреженный SPLADE"]
  D --> P1["Prefetch Qdrant: dense"]
  S --> P2["Prefetch Qdrant: sparse"]
  P1 --> F["Слияние DBSF"]
  P2 --> F
  F --> T["Top-k чанков"]
  T --> L["LLM"]
  L --> A["Ответ"]
```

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
