---
title: "Memgraph для Graph RAG: GQLAlchemy, Lab и GraphChat"
description: "Примеры Memgraph с GQLAlchemy: объектно-графовое отображение, конструктор запросов, очистка локальной базы, GraphChat и сравнение с Neo4j."
---

Memgraph — графовая база в оперативной памяти на C++, совместимая с Bolt и Cypher и поставляемая с алгоритмами MAGE. Для Python у неё есть объектно-графовый маппер `gqlalchemy`. В `docker-compose.yaml` Memgraph Core открывает порт 7600 (проброс Bolt) с логином `memgraph` и паролем `memgraph-password`; Memgraph Lab работает на порту 3003.

```bash
docker compose up -d memgraph_core memgraph_lab
```

## Примеры

- `first_query.py` очищает базу, создаёт узел `FirstNode` с сообщением и печатает `Hello, World!`.
- `ogm.py` использует объектно-графовое отображение GQLAlchemy: классы `User` и `Friend` превращаются в узлы и связи, затем скрипт обновляет возраст Alice.
- `query_building.py` строит похожие операции декларативным конструктором запросов GQLAlchemy: `create`, `match`, `set_` и Python-классы узлов.

```bash
uv run python -m src.modules.graph_rag.memgraph_examples.first_query
uv run python -m src.modules.graph_rag.memgraph_examples.ogm
uv run python -m src.modules.graph_rag.memgraph_examples.query_building
```

Каждый пример для Memgraph начинается с `MATCH (n) DETACH DELETE n`, то есть удаляет существующие узлы в подключённой базе. Используйте только локальный учебный экземпляр.

В Memgraph Lab на порту 3003 есть GraphChat — чат с LLM по графу. На реальных данных давайте ему доступ только на чтение: в примере курса агент ищет «Человека-паука» по приблизительному имени, перебирает узлы и уточняет запрос.

## Сравнение с Neo4j

Neo4j хранит данные на диске с кэшем и написан на Java; он даёт ACID-транзакции, большую экосистему и отдельные векторные индексы. Memgraph держит граф в памяти, написан на C++ и рассчитан на быстрый обход и встроенную графовую аналитику. Обе базы понимают Cypher и Bolt; для примеров курса разница в основном в развёртывании и Python-клиенте.

| Критерий | Memgraph | Neo4j |
|---|---|---|
| Хранение | В оперативной памяти | Диск и кэш |
| Обходы | Очень быстрые на живых данных | Зависят от диска и кэша |
| Алгоритмы | MAGE на живом графе | На снимках или через библиотеки |
| Экосистема | Меньше, есть Lab и GraphChat | Больше, ACID, браузерный UI |

## Исходники

- [first_query.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/graph_rag/memgraph_examples/first_query.py)
- [ogm.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/graph_rag/memgraph_examples/ogm.py)
- [query_building.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/graph_rag/memgraph_examples/query_building.py)

## Куда идти дальше

Читайте [продвинутый GraphRAG](../advanced-graphrag/), переходите к [Neo4j и Cypher](../neo4j/) или вернитесь к [обзору Graph RAG](../).
