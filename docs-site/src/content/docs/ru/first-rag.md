---
title: "Первый RAG на n-граммах: как работает поиск"
description: "Соберите минимальный RAG без эмбеддингов: индекс из символьных n-грамм, поиск совпадений и оценка Hit Rate@k на датасете."
---

Прежде чем переходить к эмбеддингам и векторным базам, полезно увидеть поиск в самом простом виде. В этом примере собирается наивный RAG над небольшим датасетом новостей: документы ищутся по символьным n-граммам, то есть кусочкам текста фиксированной длины. Здесь нет нейросети и векторной базы, но схема уже та же: найти контекст, вставить его в промпт, получить ответ.

## Как это устроено

Файл `ru.txt` содержит документы, разделённые пустыми строками. `NGramKnowledgeStorage` читает файл, присваивает каждому документу номер и строит инвертированный индекс:

1. Для каждого документа извлекаются все символьные n-граммы длины `n` (по умолчанию 3).
2. Хранилище запоминает, в каких документах встречается каждая n-грамма.
3. По запросу `NGramRetriever` извлекает те же n-граммы, считает, сколько из них нашлось в каждом документе, и возвращает `k` документов с наибольшим числом совпадений.

```mermaid
flowchart LR
  Q["Вопрос"] --> R["NGramRetriever"]
  S["NGramKnowledgeStorage"] --> R
  R --> C["Top-k документов"]
  C --> P["Контекст в промпте"]
  Q --> P
  P --> L["LLM"]
  L --> A["Ответ"]
```

Найденные документы склеиваются в контекст. Модель получает вопрос и контекст и отвечает по-русски, как просит системный промпт в `app.py`.

## Запуск примера

```bash
uv run python -m src.modules.first_rag.app -n 3 -k 2 --query "Почему спасатели не могут приблизиться к семи молодым Ки-Лир, впавшим в кататонию в заброшенной шахте?"
```

CLI печатает найденные фрагменты с `doc_id` и числом совпадений, затем системный и пользовательский промпты и ответ модели. Ожидаемый ответ описан в README модуля; небольшие различия в формулировках нормальны, потому что текст генерирует LLM. Для запуска нужен ключ LLM API в `.env`.

## Оценка поиска

```bash
uv run python -m src.modules.first_rag.eval -n 3 -k 2
```

`eval.py` читает `evaluation.csv`, находит top-`k` документов для каждого вопроса и проверяет, попал ли ожидаемый номер документа в выдачу. Эта метрика называется `Hit Rate@k`. На встроенном датасете текущий запуск печатает:

```text
===== FINAL RESULTS =====
N queries: 25
Hit Rate@2: 0.96
```

Оценка использует только локальный датасет и поисковик, поэтому не обращается к LLM. В Windows с консолью в кодировке cp1251 символы галочек могут вызвать `UnicodeEncodeError`; включите вывод UTF-8 на время запуска:

```powershell
$env:PYTHONIOENCODING='utf-8'
uv run python -m src.modules.first_rag.eval -n 3 -k 2
```

## Ограничения

Символьные n-граммы сравнивают текст буквально. Они не видят синонимов, порядка слов и смысла: вопрос про «лекарство» не найдёт документ, где сказано только «лечение». Следующий шаг — представлять смысл через векторы, то есть эмбеддинги.

## Исходники

- [src/modules/first_rag/app.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/first_rag/app.py)
- [src/modules/first_rag/eval.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/first_rag/eval.py)
- [src/modules/first_rag/readme.md](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/first_rag/readme.md)
- [src/datasets/qi_lir_news/ru.txt](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/datasets/qi_lir_news/ru.txt)
- [src/datasets/qi_lir_news/evaluation.csv](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/datasets/qi_lir_news/evaluation.csv)

## Куда идти дальше

Вернитесь к [быстрому старту](../quickstart/), если ещё не настроили `.env`. Дальше изучите [эмбеддинги](../embeddings/): как текст превращается в векторы, отражающие смысл.
