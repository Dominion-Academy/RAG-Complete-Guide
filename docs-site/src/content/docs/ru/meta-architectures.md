---
title: "Мета-архитектуры RAG: когда обычного RAG недостаточно"
description: "Сравниваем адаптивный, корректирующий, итеративный, агентный и самопроверяющий RAG, случай с всем контекстом в промпте и мультимодальный RAG."
---

Базовый RAG один раз находит чанки и один раз генерирует ответ. Этого не хватает, когда поиск не нужен, когда найденные документы нерелевантны, когда контекста мало или когда вопрос требует нескольких шагов и инструментов. Мета-архитектуры добавляют вокруг поиска решение или цикл.

Все примеры раздела используют одни и те же документы службы поддержки из `src/datasets/ai_helpdesk/data/`. Большинство вызывает `create_helpdesk_retriever()` из `src/modules/meta_architectures/common.py`: он пересоздаёт коллекцию Qdrant `meta_architectures_helpdesk` с мультиязычной моделью эмбеддингов `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2` и режет документы на чанки до 1200 символов. Для этих примеров запустите Qdrant (`docker compose up -d qdrant`) и укажите `LLM_BASE_URL`, `LLM_MODEL` и `LLM_API_KEY` в `.env`.

## Сравнение

| Подход | Что добавляет | Когда использовать |
|---|---|---|
| All Data in Context | Поиска нет: весь корпус кладётся в промпт | Документы помещаются в окно контекста и редко меняются |
| Adaptive RAG | Маршрутизатор выбирает между прямым ответом и векторным поиском | Многие простые вопросы не требуют поиска |
| Corrective RAG | Оценивает найденные документы и переписывает запрос при неудачном поиске | Качество поиска нестабильно, запросы часто плохие |
| Iterative RAG | Проверяет достаточность контекста и добирает документы | Вопросы на несколько шагов требуют фактов из разных документов |
| Agentic RAG | Даёт модели инструменты и наблюдение за результатами | Нужны поиск и вычисления или другие действия |
| Self-RAG | Модель критикует свой ответ и перегенерирует его при провале проверки | Ответы должны опираться на найденные документы |
| Multimodal RAG | Индексирует изображения вместе с текстом или страницы целиком | В документах есть схемы, таблицы, сканы или скриншоты интерфейса |

## All Data in Context

`all_data_in_context.py` читает файлы службы поддержки и печатает их количество и общий размер. `AllDataInContextRAG` отправляет все документы в промпт и печатает ответ с числом входных токенов. В запуске из курса шесть документов службы поддержки заняли 39 054 символа, и один вопрос стоил около 13 000 входных токенов.

Затем `CompressedContextRAG` через `FastEmbedReranker` ранжирует документы относительно вопроса и оставляет только то, что помещается в `max_chars=8000`, при необходимости обрезая последний документ. Скрипт печатает выбранные документы и их размер, затем ответ и число входных токенов: в том же запуске два документа на 8 000 символов заняли около 2 700 токенов. Числа зависят от токенизатора и модели, но порядок показывает цену отправки всего корпуса.

All Data in Context не нужен Qdrant, достаточно ключа LLM и модели эмбеддингов для реранкера. Подход подходит небольшому редко меняющемуся корпусу и вопросам, где полезно видеть весь текст. Он проигрывает обычному RAG, когда корпус растёт или часто обновляется: каждый вопрос заново отправляет все документы, а модель хуже использует информацию из середины длинного промпта (эффект lost in the middle). Перед тем как полагаться на сжатие, проверьте на своих вопросах, что в отобранных документах остались нужные факты.

## Multimodal RAG

В курсе это концептуальная тема: запускаемого мультимодального примера в репозитории нет. Текстовое извлечение теряет схемы, графики, структуру таблиц и скриншоты интерфейса; у сканов может не быть текстового слоя без OCR. Мультимодальный RAG индексирует изображения вместе с текстом или работает со страницами как с картинками:

- **OCR и разбор вёрстки** превращают сканы в текст, после чего работает обычный текстовый RAG. Layout-aware парсеры сохраняют заголовки, таблицы и порядок чтения, но визуальные связи и плохие сканы всё равно теряют информацию.
- **Описания через VLM** просят vision-language модель написать описание каждого изображения или страницы при индексации; поиск идёт по описаниям, а исходное изображение передаётся VLM для ответа. Описание может упустить или выдумать деталь.
- **Совместные эмбеддинги** помещают текст и изображения в одно векторное пространство. CLIP обучает энкодер изображений и текстовый энкодер на парах «картинка — подпись»; текстовый вопрос сравнивается с векторами изображений без промежуточного описания. Это находит визуальный контент, который трудно описать словами, но требует специальных моделей и больше памяти.

CLIP и похожие модели плохо справляются с плотным мелким текстом, точным подсчётом объектов, пространственными отношениями («красный квадрат слева от синего круга») и мелкими деталями; результат зависит от домена и языка. Подходы с отложенным взаимодействием вроде ColPali кодируют страницы как наборы векторов патчей и лучше ищут по визуально насыщенным PDF, но индекс получается тяжелее. Для генерации VLM получает вопрос, текстовые фрагменты и пронумерованные изображения с файлом и страницей.

Практический чеклист: сначала проверьте качество извлечения текста на десяти типичных документах; храните метаданные каждого изображения и страницы (файл, страница, раздел, версия, URL); выберите между описаниями и совместными эмбеддингами; объединяйте текстовую и визуальную выдачу и цитируйте оба источника; ограничивайте число и разрешение изображений в ответе; проверяйте на своих вопросах поиск, чтение VLM и точность цитат по тексту, таблицам, графикам и скриншотам; разграничивайте доступ и считайте изображения документов недоверенным вводом, потому что на картинке может быть текст с промпт-инъекцией.

## Запуск примеров

```bash
uv run python -m src.modules.meta_architectures.all_data_in_context
uv run python -m src.modules.meta_architectures.adaptive_rag
uv run python -m src.modules.meta_architectures.corrective_rag
uv run python -m src.modules.meta_architectures.iterative_rag
uv run python -m src.modules.meta_architectures.agentic_rag
uv run python -m src.modules.meta_architectures.self_rag
```

При первом запуске скачиваются модели эмбеддингов и реранкера. Каждый скрипт печатает поля, описанные на его странице, и итоговый ответ. Всем скриптам, кроме `all_data_in_context`, нужен Qdrant; все обращаются к LLM и требуют учётные данные в `.env`.

## Исходники

- [common.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/meta_architectures/common.py)
- [all_data_in_context.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/meta_architectures/all_data_in_context.py)
- [adaptive_rag.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/meta_architectures/adaptive_rag.py)
- [corrective_rag.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/meta_architectures/corrective_rag.py)
- [iterative_rag.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/meta_architectures/iterative_rag.py)
- [agentic_rag.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/meta_architectures/agentic_rag.py)
- [self_rag.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/meta_architectures/self_rag.py)
- [src/meta_architectures/all_data_in_context.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/meta_architectures/all_data_in_context.py)
- [src/meta_architectures/adaptive_rag.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/meta_architectures/adaptive_rag.py)
- [src/meta_architectures/corrective_rag.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/meta_architectures/corrective_rag.py)
- [src/meta_architectures/iterative_rag.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/meta_architectures/iterative_rag.py)
- [src/meta_architectures/agentic_rag.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/meta_architectures/agentic_rag.py)
- [src/meta_architectures/self_rag.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/meta_architectures/self_rag.py)

## Следующие страницы

- [Adaptive RAG](../meta-architectures/adaptive-rag/)
- [Corrective RAG](../meta-architectures/corrective-rag/)
- [Iterative RAG](../meta-architectures/iterative-rag/)
- [Agentic RAG](../meta-architectures/agentic-rag/)
- [Self-RAG](../meta-architectures/self-rag/)
