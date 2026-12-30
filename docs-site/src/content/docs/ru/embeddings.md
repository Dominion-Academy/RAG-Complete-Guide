---
title: "Эмбеддинги для RAG: векторы и близость"
description: "Как эмбеддинги превращают текст в векторы, как косинусная близость измеряет смысл и чем отличаются Transformers, Sentence Transformers, FastEmbed и Ollama."
---

Эмбеддинги позволяют искать по смыслу, а не по совпадению слов. Модель эмбеддингов превращает текст в вектор чисел фиксированной длины. У текстов с близким смыслом векторы направлены похоже, даже если общих слов в них нет.

## Как измеряется близость

Текст разбивается на токены, проходит через нейросетевой энкодер и сворачивается в один вектор. В примерах используется **косинусная близость**: косинус угла между двумя векторами. Для одинаково направленных векторов она близка к 1, для несвязанных текстов — к 0.

В бенчмарке из репозитория три предложения:

- запрос: "What is the capital of France?"
- позитив: "Paris is the capital of France."
- негатив: "London is the capital of England."

Хорошая модель даёт позитивному предложению более высокую близость к запросу, чем негативному.

## Четыре способа получить эмбеддинги

- **Transformers** (`transformers_usage.py`) загружает `AutoModel` и `AutoTokenizer`, усредняет векторы токенов через mean pooling и сравнивает четыре модели, включая `bert-base-uncased` и `roberta-base`. Сначала поставьте необязательные библиотеки: `uv pip install torch transformers`.
- **Sentence Transformers** (`sentence_transformers_usage.py`) использует класс `SentenceTransformer` и модели `all-MiniLM-L6-v2`, `multi-qa-mpnet-base-dot-v1`, `intfloat/multilingual-e5-small`. Установка: `uv pip install sentence-transformers`.
- **FastEmbed** (`fastembed_usage.py`) уже входит в зависимости проекта. Он скачивает компактные ONNX-модели вроде `BAAI/bge-small-en` и сам добавляет нужные префиксы для запроса и документа. Остальные примеры гида используют `FastEmbedEmbeddingsModel` из `src/components/embeddings.py` по той же причине.
- **Ollama** (`ollama_usage.py`) обращается к локальному серверу Ollama через `ollama.embed` и модели вроде `nomic-embed-text`. Запустите сервер: `docker compose up -d ollama` и скачайте нужные модели, например `docker compose exec ollama ollama pull nomic-embed-text`.

## Запуск примеров

```bash
uv run python -m src.modules.vector_search.bert_embeddings.fastembed_usage
uv run python -m src.modules.vector_search.bert_embeddings.transformers_usage
uv run python -m src.modules.vector_search.bert_embeddings.sentence_transformers_usage
uv run python -m src.modules.vector_search.bert_embeddings.ollama_usage
```

При первом запуске модели скачиваются из интернета. Каждый скрипт печатает сводную таблицу: имя модели, `Sim+`, `Sim-` и время кодирования. Для позитивного предложения `Sim+` должен заметно превышать `Sim-`. Примерам на Transformers и Sentence Transformers нужны необязательные пакеты выше, примеру на Ollama — запущенный сервис Ollama.

## Исходники

- [transformers_usage.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/vector_search/bert_embeddings/transformers_usage.py)
- [sentence_transformers_usage.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/vector_search/bert_embeddings/sentence_transformers_usage.py)
- [fastembed_usage.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/vector_search/bert_embeddings/fastembed_usage.py)
- [ollama_usage.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/vector_search/bert_embeddings/ollama_usage.py)
- [src/components/embeddings.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/components/embeddings.py)
- [src/components/similarity.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/components/similarity.py)

## Куда идти дальше

Эмбеддинги отвечают на вопрос «что близко по смыслу?». Следующая тема объясняет, где хранить тысячи векторов и как искать по ним быстро: [векторные базы данных](../vector-databases/).
