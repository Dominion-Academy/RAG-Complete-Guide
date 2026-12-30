---
title: "Разбиение текста на чанки для RAG"
description: "Как делить текст на абзацы, куски с перекрытием и рекурсивно, и как размер чанка влияет на близость к запросу при поиске."
---

Перед эмбеддингом документ нужно разбить на чанки. Слишком большой чанк размывает смысл: вектор усредняет несколько тем. Слишком маленький теряет контекст, нужный для ответа. Перекрытие между соседними чанками не даёт разрезать предложение на границе.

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

Точные числа зависят от версии модели; важен принцип: у чанков разной длины разная близость к запросу.

## Исходники

- [split_by_paragraph_demo.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/vector_search/text_spliiters_demo/split_by_paragraph_demo.py)
- [split_by_chars_with_overlap_demo.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/vector_search/text_spliiters_demo/split_by_chars_with_overlap_demo.py)
- [recursive_split_demo.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/vector_search/text_spliiters_demo/recursive_split_demo.py)
- [src/components/text_splitters.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/components/text_splitters.py)
- [src/components/embeddings.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/components/embeddings.py)
- [src/components/similarity.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/components/similarity.py)

## Куда идти дальше

Дальше посмотрите, как переписать вопрос перед поиском, в статье [Подготовка запроса](../pre-retrieval/).
