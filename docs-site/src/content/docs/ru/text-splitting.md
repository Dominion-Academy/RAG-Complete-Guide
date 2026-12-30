---
title: "Разбиение текста на чанки для RAG: стратегии и перекрытие"
description: "Как делить текст на абзацы, окна фиксированной длины с перекрытием и рекурсивно, и почему размер чанка меняет качество поиска."
---

Перед эмбеддингом документ нужно разбить на чанки (chunks) — куски, которые помещаются в промпт и остаются содержательными. У размера чанка есть компромисс:

- Слишком большой чанк размывает смысл: вектор усредняет несколько тем, а лишние детали снижают близость к точному вопросу.
- Слишком маленький теряет контекст: местоимения, ссылки и вторая половина ответа оказываются в другом чанке, и ни один из кусков не подходит хорошо.
- Перекрытие (overlap) между соседними чанками не даёт разрезать предложение на границе. Например, чанк на 256 токенов с перекрытием 64 токена с каждой стороны делит контекст с соседями.

## Как устроено разбиение

Сплиттеры в `src/components/text_splitters.py` используют разные правила:

- **Окна по символам.** `split_by_chars_with_overlap(text, max_chars, overlap)` режет текст на окна фиксированной длины и сдвигает начало на `max_chars - overlap`. Для строки `"векторизация"` при `max_chars=5` и `overlap=2` получатся чанки `"векто"`, `"ториз"`, `"изаци"`, `"ция"`.
- **Разделители.** `split_by_paragraph(text, sep="\n")` делит текст по выбранному разделителю и хранит абзацы целиком; абзац обычно несёт законченную мысль.
- **Рекурсивное разбиение.** `recursive_split(text, max_chars=512, overlap=64)` сначала пробует крупные разделители (`"\n\n"`, затем `"\n"`, затем `". "`) и возвращается к более мелким для частей, которые всё ещё не влезают; когда разделителей не остаётся, вызывает разбиение по символам. В реализации этого репозитория `overlap` передаётся только в этот запасной вариант, а части склеиваются без восстановления разделителя, поэтому на чанки, созданные разделителями, перекрытие не влияет.
- **Разбиение с учётом контента.** В Markdown заголовки `#`, `##`, `###` задают естественные границы; блоки кода в тройных обратных кавычках лучше не разрывать; таблицу логично хранить целиком или резать по строкам, повторяя шапку. В юридических документах границы находят регулярными выражениями по заголовкам статей и разделов.

Эмбеддинговые модели и LLM считают токены, а не символы. Грубое правило: 2–4 токена на русское слово и около одного токена на английское; `tiktoken` даёт точный подсчёт для моделей OpenAI, но добавляет нагрузку на запуск. Оставлять ли разделитель внутри чанка — вопрос стиля: пунктуация почти не влияет на эмбеддинг, а ограждения блоков кода лучше убирать. Более дорогие варианты — попросить LLM определить смысловые границы или векторизовать предложения и резать там, где близость соседних предложений резко падает.

## Три способа разбиения в репозитории

Каждый демо-скрипт считает эмбеддинги чанков через FastEmbed и печатает номер чанка, его длину и косинусную близость к запросу "What is the Berry Export Summary 2028 and what is its purpose?".

- `split_by_paragraph_demo.py` делит текст по переводам строки через `split_by_paragraph(text, sep="\n")`. Каждый абзац становится отдельным чанком.
- `split_by_chars_with_overlap_demo.py` перебирает `split_by_chars_with_overlap` для сочетаний `max_chars` 128, 256, 512 и 1024 и `overlap` 0 и 64. По выводу видно, как размер чанка и перекрытие меняют близость.
- `recursive_split_demo.py` вызывает `recursive_split(text, max_chars=512, overlap=64)`: сплиттер сначала пробует крупные разделители, потом более мелкие и держит чанки в пределах лимита.

Запуск из корня репозитория:

```bash
uv run python -m src.modules.vector_search.text_spliiters_demo.split_by_paragraph_demo
uv run python -m src.modules.vector_search.text_spliiters_demo.split_by_chars_with_overlap_demo
uv run python -m src.modules.vector_search.text_spliiters_demo.recursive_split_demo
```

Ключи API не нужны: демо используют локальную модель FastEmbed, которая скачивается при первом запуске. Рекурсивный пример печатает строки вида `номер_чанка длина_символов близость`, например:

```text
0 380 0.52
1 506 0.7
2 246 0.52
```

Точные числа зависят от версии модели; важен принцип: у чанков разной длины разная близость к запросу. Разбиение часто влияет на качество поиска сильнее, чем замена одной модели эмбеддингов на другую.

## Исходники

- [split_by_paragraph_demo.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/vector_search/text_spliiters_demo/split_by_paragraph_demo.py)
- [split_by_chars_with_overlap_demo.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/vector_search/text_spliiters_demo/split_by_chars_with_overlap_demo.py)
- [recursive_split_demo.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/vector_search/text_spliiters_demo/recursive_split_demo.py)
- [src/components/text_splitters.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/components/text_splitters.py)
- [src/components/embeddings.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/components/embeddings.py)
- [src/components/similarity.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/components/similarity.py)

## Куда идти дальше

Дальше посмотрите, как переписать вопрос перед поиском, в статье [Подготовка запроса](../pre-retrieval/).
