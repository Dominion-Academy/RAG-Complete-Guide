---
title: "Эмбеддинги для RAG: векторы, близость и выбор модели"
description: "Как эмбеддинги превращают текст в векторы, как косинусная близость измеряет смысл и чем отличаются Transformers, Sentence Transformers, FastEmbed и Ollama."
---

Эмбеддинги (embeddings) позволяют искать по смыслу, а не по совпадению слов. Модель эмбеддингов превращает текст в вектор чисел фиксированной длины. У текстов с близким смыслом векторы направлены похоже, даже если общих слов в них нет.

## Почему лексический поиск не справляется

Символьные n-граммы и поиск по словам работают, пока запрос использует те же термины, что и документы. Они ломаются в четырёх частых случаях:

- **Синонимы**: «врач» и «доктор», «разработчик» и «программист» — разные строки.
- **Многозначные слова**: «ручка» может быть дверной или шариковой; лексический индекс смешивает оба значения.
- **Аббревиатуры и жаргон**: «бдшка» и «джс» не совпадут с «база данных» и «JavaScript».
- **Заимствования и переводы**: пользователь пишет «эндпоинт», а в документации сказано «endpoint» или «API».

Семантический поиск смотрит на смысл за словами. Два текста об одном и том же получают близкие векторы даже без общих терминов, поэтому вопрос «где взять креды от продовой базы» может найти документ про секреты в Vault.

## Как измеряется близость

Текст разбивается на токены, проходит через нейросетевой энкодер и сворачивается в один вектор. В примерах используется **косинусная близость** (cosine similarity): косинус угла между двумя векторами.

```text
cos(A, B) = (A · B) / (|A| · |B|)
```

Для одинаково направленных векторов она близка к 1, для несвязанных текстов — к 0. FastEmbed возвращает векторы, нормализованные по L2, поэтому их скалярное произведение равно косинусной близости; поэтому в примерах Qdrant можно использовать `Distance.DOT`.

В бенчмарке из репозитория три предложения:

- запрос: "What is the capital of France?"
- позитив: "Paris is the capital of France."
- негатив: "London is the capital of England."

Хорошая модель даёт позитивному предложению более высокую близость к запросу, чем негативному.

## От BERT к моделям эмбеддингов

BERT — энкодер, обученный на маскировании токенов и предсказании следующего предложения. Если усреднить векторы его токенов или взять токен `[CLS]`, похожие предложения не станут близкими: BERT не обучали сравнению предложений. Sentence-BERT исправляет это контрастным обучением на тройках «якорь, позитив, негатив», и каждый текст получает один вектор, который можно переиспользовать.

Модели с instruction tuning (E5, BGE, GTE) принимают перед запросом инструкцию или префикс задачи. FastEmbed сам добавляет нужные префиксы `query:` и `passage:`, а в ручном скрипте их нужно передавать явно. ColBERT хранит вектор на каждый токен и сравнивает токены с отложенным взаимодействием: редкие термины сохраняются лучше, но векторов требуется намного больше. Выбор модели зависит от языка, домена, размерности, длины контекста и железа; сравнивайте кандидатов на своих запросах, а публичные сравнения ищут в бенчмарке MTEB.

## Четыре способа получить эмбеддинги

- **Transformers** (`transformers_usage.py`) загружает `AutoModel` и `AutoTokenizer`, усредняет векторы токенов через mean pooling и сравнивает четыре модели: `bert-base-uncased`, `roberta-base`, `distilbert-base-uncased` и `Nischal2015/sbert_eng_ques`. Сначала поставьте необязательные библиотеки: `uv pip install torch transformers`.
- **Sentence Transformers** (`sentence_transformers_usage.py`) использует класс `SentenceTransformer` и модели `all-mpnet-base-v2`, `multi-qa-mpnet-base-dot-v1`, `all-MiniLM-L6-v2`, а также `intfloat/multilingual-e5-small` с префиксами `query:` и `passage:`. Установка: `uv pip install sentence-transformers`.
- **FastEmbed** (`fastembed_usage.py`) уже входит в зависимости проекта. Он скачивает компактные ONNX-модели вроде `BAAI/bge-small-en` и сам добавляет нужные префиксы для запроса и документа. Остальные примеры курса используют `FastEmbedEmbeddingsModel` из `src/components/embeddings.py`; модель по умолчанию у неё — `sentence-transformers/all-MiniLM-L6-v2`.

```python
from fastembed import TextEmbedding

model = TextEmbedding(model_name="sentence-transformers/all-MiniLM-L6-v2")
query_vec = next(model.query_embed(["What is the capital of France?"]))
doc_vec = next(model.passage_embed(["Paris is the capital of France."]))
```

- **Ollama** (`ollama_usage.py`) обращается к локальному серверу Ollama через `ollama.embed` и модели `nomic-embed-text`, `jina/jina-embeddings-v2-base-en`, `all-minilm:v2`. Запустите сервер: `docker compose up -d ollama` и скачайте нужные модели, например `docker compose exec ollama ollama pull nomic-embed-text`. Префиксы запроса и документа Ollama сам не добавляет.

## Запуск примеров

```bash
uv run python -m src.modules.vector_search.bert_embeddings.fastembed_usage
uv run python -m src.modules.vector_search.bert_embeddings.transformers_usage
uv run python -m src.modules.vector_search.bert_embeddings.sentence_transformers_usage
uv run python -m src.modules.vector_search.bert_embeddings.ollama_usage
```

При первом запуске модели скачиваются из интернета. Каждый скрипт печатает запрос, позитивное и негативное предложения, близость по каждой модели и сводную таблицу: имя модели, `Sim+`, `Sim-` и время кодирования. Для позитивного предложения `Sim+` должен заметно превышать `Sim-`. Примерам на Transformers и Sentence Transformers нужны необязательные пакеты выше, примеру на Ollama — запущенный сервис Ollama.

## Исходники

- [transformers_usage.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/vector_search/bert_embeddings/transformers_usage.py)
- [sentence_transformers_usage.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/vector_search/bert_embeddings/sentence_transformers_usage.py)
- [fastembed_usage.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/vector_search/bert_embeddings/fastembed_usage.py)
- [ollama_usage.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/vector_search/bert_embeddings/ollama_usage.py)
- [src/components/embeddings.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/components/embeddings.py)
- [src/components/similarity.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/components/similarity.py)

## Куда идти дальше

Эмбеддинги отвечают на вопрос «что близко по смыслу?». Следующая тема объясняет, где хранить тысячи векторов и как искать по ним быстро: [векторные базы данных](../vector-databases/).
