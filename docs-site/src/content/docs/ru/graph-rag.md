---
title: "Graph RAG: граф знаний с Neo4j и Memgraph"
description: "Используем граф знаний в RAG: извлекаем сущности и связи, читаем схему графа, генерируем Cypher-запросы и отвечаем на вопросы с Neo4j и Memgraph."
---

Graph RAG хранит знания в виде узлов и связей, а не плоских текстовых чанков. Графовая база отвечает на вопросы, где нужно пройти по связям: кто работает в какой компании, какое событие произошло в каком городе, какой объект принадлежит какому человеку. Пайплайн извлекает схему графа, просит LLM написать Cypher-запрос под вопрос, выполняет запрос и передаёт результат обратно модели как контекст.

## Сервисы и порты

В `docker-compose.yaml` описаны две графовые базы. Neo4j доступна по `neo4j://localhost:7687` с логином `neo4j` и паролем `neo4j-password`; веб-интерфейс на порту 7474. Memgraph Core открывает порт 7600 (проброс Bolt) с логином `memgraph` и паролем `memgraph-password`; Memgraph Lab работает на порту 3003. Запускайте только то, что нужно:

```bash
docker compose up -d neo4j
docker compose up -d memgraph_core memgraph_lab
```

## Примеры для Neo4j

- `first_query.py` подключается к Neo4j и выполняет `MATCH (p:Person) RETURN count(p)`, печатая число узлов `Person`.
- `schema_extraction.py` через `Neo4jSchemaExtractor` читает метки узлов, типы связей и свойства и печатает схему текстом.
- `extract_graph_from_text.py` читает все markdown-файлы из `src/datasets/ai_helpdesk/data/`, отправляет текст в LLM со строгой Pydantic-схемой (`Person`, `Organization`, `Location`, `Event`, `Object`) и записывает сущности и связи в Neo4j через `MERGE`. Нужны ключ LLM и запущенный Neo4j; запустите скрипт до демо пайплайна, чтобы наполнить граф.
- `graphrag_pipeline.py` собирает `GraphRAG` из Cypher-исполнителя, извлекателя схемы и LLM, задаёт вопрос и печатает ответ. Нужны заполненный Neo4j и ключ LLM.

```bash
uv run python -m src.modules.graph_rag.neo4j_examples.first_query
uv run python -m src.modules.graph_rag.neo4j_examples.schema_extraction
uv run python -m src.modules.graph_rag.neo4j_examples.extract_graph_from_text
uv run python -m src.modules.graph_rag.neo4j_examples.graphrag_pipeline
```

Примеры для Neo4j используют драйвер `neo4j` с адресом и учётными данными, захардкоженными в каждом скрипте (`neo4j://localhost:7687`, `neo4j` / `neo4j-password`); из `src/settings.py` берутся только настройки LLM. `extract_graph_from_text.py` и `graphrag_pipeline.py` требуют `LLM_BASE_URL`, `LLM_MODEL` и `LLM_API_KEY` в `.env`. На пустой базе Neo4j `first_query.py` печатает `0`, а `schema_extraction.py` ещё нечего описывать.

## Примеры для Memgraph

- `first_query.py` очищает базу, создаёт узел `FirstNode` с сообщением и печатает `Hello, World!`.
- `ogm.py` использует объектно-графовое отображение GQLAlchemy: классы `User` и `Friend` превращаются в узлы и связи, затем скрипт обновляет возраст Alice.
- `query_building.py` строит похожие операции декларативным конструктором запросов GQLAlchemy: `create`, `match`, `set_` и Python-классы узлов.

```bash
uv run python -m src.modules.graph_rag.memgraph_examples.first_query
uv run python -m src.modules.graph_rag.memgraph_examples.ogm
uv run python -m src.modules.graph_rag.memgraph_examples.query_building
```

Каждый пример для Memgraph начинается с `MATCH (n) DETACH DELETE n`, то есть удаляет существующие узлы в подключённой базе. Используйте только локальный учебный экземпляр.

## Исходники

- [first_query.py (Neo4j)](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/graph_rag/neo4j_examples/first_query.py)
- [schema_extraction.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/graph_rag/neo4j_examples/schema_extraction.py)
- [graphrag_pipeline.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/graph_rag/neo4j_examples/graphrag_pipeline.py)
- [extract_graph_from_text.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/graph_rag/neo4j_examples/extract_graph_from_text.py)
- [first_query.py (Memgraph)](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/graph_rag/memgraph_examples/first_query.py)
- [ogm.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/graph_rag/memgraph_examples/ogm.py)
- [query_building.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/graph_rag/memgraph_examples/query_building.py)
- [src/architectures/graph_rag.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/architectures/graph_rag.py)
- [src/components/graph_schema_extractors.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/components/graph_schema_extractors.py)
- [src/components/graph_query_executor.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/components/graph_query_executor.py)

## Куда идти дальше

Ещё один структурированный источник — реляционная база данных. Переходите к [SQL RAG и Text-to-SQL](../sql-rag/).
