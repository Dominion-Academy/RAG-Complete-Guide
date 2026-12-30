---
title: "Neo4j и Cypher для Graph RAG: запросы, схема и примеры"
description: "Cypher и Neo4j: создание узлов и связей, MERGE вместо дублей, чтение и удаление, извлечение схемы и построение графа из текста через LLM."
---

Neo4j хранит узлы, связи и свойства раздельно и ходит по соседям по указателям (index-free adjacency). Протокол Bolt на порту 7687 передаёт запросы Cypher. Запуск: `docker compose up -d neo4j`; логин `neo4j` / `neo4j-password`, веб-интерфейс на `http://localhost:7474`.

## Основы Cypher

У узла есть метки вроде `:Person` и свойства в `{...}`. `CREATE` каждый раз добавляет новый шаблон, поэтому повторный запуск создаёт дубли:

```cypher
CREATE (a:Person {name: 'Alice'})-[:FRIEND {since: 2020}]->(b:Person {name: 'Bob'})
```

`MERGE` находит существующий шаблон или создаёт его:

```cypher
MERGE (p:Person {name: 'Alice'})
RETURN p
```

Уже существующие дубли `MERGE` не удаляет. `MATCH` с `WHERE` читает данные, `SET` меняет свойства, `REMOVE` удаляет свойство или метку, `DELETE` удаляет связи или узел без связей. `DETACH DELETE` удаляет узел вместе со всеми связями; `MATCH (n) DETACH DELETE n` очищает всю базу.

Python-драйвер подключается по адресу с логином и паролем:

```python
from neo4j import GraphDatabase

driver = GraphDatabase.driver("neo4j://localhost:7687", auth=("neo4j", "neo4j-password"))
records, _, _ = driver.execute_query("MATCH (p:Person) RETURN count(p) AS count")
print(records[0]["count"])
driver.close()
```

## Схема и извлечение графа

`Neo4jSchemaExtractor` вызывает `db.schema.nodeTypeProperties()` и `db.schema.relTypeProperties()`, собирает словарь меток и связей с первым типом свойства и формирует текст схемы для промпта Text2Cypher. На пустой базе схемы ещё нет.

`extract_graph_from_text.py` читает все markdown-файлы из `src/datasets/ai_helpdesk/data/`, отправляет их общий текст в LLM со строгой Pydantic-схемой (`Person`, `Organization`, `Location`, `Event`, `Object`), печатает сырой JSON-ответ и записывает сущности и связи в Neo4j через `MERGE`. Узлы получают метки `:Entity` и тип (`:Entity:Person`), свойства сливаются по `slug`, связи создаются между найденными slug (`IS_MEMBER_OF`, `IS_PART_OF`, `LOCATED_AT`, `PARTICIPATED_IN`, `INVOLVED_IN`, `OWNED_BY`). Все документы уходят одним промптом; на большем корпусе извлечение делают по документу отдельно и добавляют разрешение сущностей.

## Примеры

- `first_query.py` подключается к Neo4j и выполняет `MATCH (p:Person) RETURN count(p)`, печатая число узлов `Person`, или `0` на пустой базе.
- `schema_extraction.py` печатает схему текстом через `Neo4jSchemaExtractor`.
- `extract_graph_from_text.py` печатает сырой JSON-ответ LLM и наполняет граф; нужны ключ LLM и запущенный Neo4j.
- `graphrag_pipeline.py` собирает `GraphRAG` из Cypher-исполнителя, извлекателя схемы и LLM, задаёт вопрос «Какие есть люди?» и печатает сгенерированную строку `CYPHER:` и ответ. Нужны заполненный Neo4j и ключ LLM.

```bash
uv run python -m src.modules.graph_rag.neo4j_examples.first_query
uv run python -m src.modules.graph_rag.neo4j_examples.schema_extraction
uv run python -m src.modules.graph_rag.neo4j_examples.extract_graph_from_text
uv run python -m src.modules.graph_rag.neo4j_examples.graphrag_pipeline
```

Скрипты жёстко задают `neo4j://localhost:7687` и логин; из `src/settings.py` берутся только настройки LLM. Извлечённый граф зависит от ответа модели, поэтому число узлов и ответы различаются между запусками.

## Исходники

- [first_query.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/graph_rag/neo4j_examples/first_query.py)
- [schema_extraction.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/graph_rag/neo4j_examples/schema_extraction.py)
- [extract_graph_from_text.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/graph_rag/neo4j_examples/extract_graph_from_text.py)
- [graphrag_pipeline.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/graph_rag/neo4j_examples/graphrag_pipeline.py)

## Куда идти дальше

Сравните с [Memgraph](../memgraph/), прочитайте [продвинутый GraphRAG](../advanced-graphrag/) или вернитесь к [обзору Graph RAG](../).
