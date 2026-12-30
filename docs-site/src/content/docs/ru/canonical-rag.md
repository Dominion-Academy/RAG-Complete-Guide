---
title: "Канонический RAG: полный пайплайн с чанками и Qdrant"
description: "Полный RAG-пайплайн: загрузка документов, чанки по словам, эмбеддинги, Qdrant, поиск контекста, промпты и ответ языковой модели."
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

1. `load.py` берёт первые 100 текстов из `falcon_refined_web/data.csv`, делит каждый через `split_by_words` (по умолчанию 100 слов) и превращает чанки в объекты `Document` с номером документа и номером чанка.
2. `QdrantCollectionKnowledgeStorage` считает эмбеддинги через `FastEmbedEmbeddingsModel` и сохраняет их в коллекцию `canonical_rag_documents`.
3. `run.py` подключается к той же коллекции, достаёт `TOP_K = 3` чанка под вопрос "What is the Berry Export Summary 2028 and what is its purpose?" и собирает системный и пользовательский промпты.
4. Модель получает вопрос и найденный контекст и отвечает по-английски.

Пассаж примерно на 100 слов держит контекст собранным. Ответ часто умещается в одно-два предложения, а целые документы добавляют лишний текст и увеличивают число токенов. Три найденных чанка вместо целых документов оставляют в промпте несколько сотен токенов вместо нескольких тысяч. Компромисс очевиден: мелкие пассажи точнее ищутся, но слишком мелкий чанк теряет окружающий контекст.

## Как собирается промпт

Оба промпта в `run.py` — объекты `string.Template`:

```python
SYSTEM_PROMPT = Template(
    "You are a useful assistant. Use the language specified in $lang for your entire response. "
    "Answer the user's question briefly using only contextual data."
)
USER_PROMPT = Template("Question: $query\n\nContext (the ONLY source of truth):\n$context")
```

Модели сказано, что контекст — единственный источник истины, ответ должен быть кратким, а язык ответа задаётся явно. В `src/components/prompts.py` лежат более длинные готовые шаблоны на русском и английском. Они добавляют три группы правил:

- **Чёткие инструкции.** Отвечать только по контексту; если в контексте не хватает фактов, прямо сказать об этом; не использовать внутренние знания модели, которых нет в контексте.
- **Цитирование.** Привязывать каждое утверждение к источнику, например `[Источник: Название документа, страница]` или `[Source: Document Name, Page or Slide Number]`. Цитаты делают ответ проверяемым и увеличивают число выходных токенов.
- **Формат ответа.** Сначала прямой ответ, затем детали и источники; на составной вопрос отвечать по пунктам; использовать язык вопроса.

Похожий приём добавляет после ответа уровень уверенности: `HIGH`, `MEDIUM`, `LOW` или `NO CONFIDENCE` с коротким объяснением.

Доменные правила меняют промпт дальше. Техническая документация должна сохранять все шаги, предварительные условия, предупреждения и терминологию источника; юридический ответ цитирует текст и отделяет цитаты от интерпретации; поддержка признаёт проблему, даёт практические шаги и называет следующие действия, если в контексте нет полного решения. Эти правила закрывают три вида галлюцинаций в RAG: фактические утверждения, которых нет в документах, правдоподобный ответ при пустом поиске и сломанную структуру ответа.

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
