---
title: "Corrective RAG: исправление плохого поиска"
description: "Как Corrective RAG оценивает найденные документы как correct, incorrect или ambiguous и переписывает запрос при неудачном поиске."
---

Corrective RAG проверяет результат поиска до генерации ответа. Если документы слабые, он переписывает запрос и ищет заново, а не передаёт модели плохой контекст.

## Как это устроено

`CorrectiveRAG` из `src/meta_architectures/corrective_rag.py` находит top-документы, затем просит LLM оценить их одной из трёх меток:

- `correct`: документы релевантны и достаточны; пайплайн отвечает по ним.
- `incorrect`: документы нерелевантны или не содержат ответа; пайплайн переписывает запрос, ищет заново и заменяет старые документы.
- `ambiguous`: документы частично релевантны; пайплайн переписывает запрос, находит дополнительные документы и объединяет их с исходными, убирая дубликаты.

Промпт переписывания просит модель сохранить ключевые сущности и факты. Если модель вернула неожиданную метку, код считает её `ambiguous`.

## Запуск демо

```bash
uv run python -m src.modules.meta_architectures.corrective_rag
```

Демо печатает `Метка` (`correct`, `incorrect` или `ambiguous`), реально использованный запрос (`Использованный запрос`), число документов, имена исходных файлов и итоговый ответ. Нужны запущенный Qdrant (`docker compose up -d qdrant`), модель эмбеддингов при первом запуске и учётные данные LLM в `.env`.

## Исходники

- [corrective_rag.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/meta_architectures/corrective_rag.py)
- [src/meta_architectures/corrective_rag.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/meta_architectures/corrective_rag.py)
- [common.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/meta_architectures/common.py)

## Куда идти дальше

Когда одного прохода поиска мало, используйте [Iterative RAG](../iterative-rag/).
