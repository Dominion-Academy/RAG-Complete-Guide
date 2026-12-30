---
title: "Пайплайны Web RAG: Snippet, полный WebRAG и Release Radar"
description: "Три веб-пайплайна из репозитория: ответы по сниппетам, полный WebRAG с бюджетами и проверкой дат и заготовка Release Radar с датасетом."
---

В репозитории три уровня веб-RAG. Все они передают в промпт пронумерованные источники и текущую дату, чтобы модель не опиралась на дату обучения. Разница в том, сколько интернета они читают до ответа.

## Полный Web RAG

`WebRAG` из `src/architectures/web_rag.py` по умолчанию берёт `max_pages=5`, `max_chars_per_page=8000` и `max_total_chars=30000`. Результаты нескольких запросов плана чередуются по рангу, URL нормализуются (хост в нижнем регистре без `www.`, путь без завершающего слэша, удаляются `utm_*` и фрагмент), дубли отбрасываются, список обрезается до `max_pages`. Результаты с готовым `content`, например `raw_content` от Tavily, не загружаются повторно; если загрузка не удалась, берётся сниппет.

Даты публикации проходят через `sanitize_published_at`: будущие даты, даты раньше 2000 года, старше 15 лет или противоречащие году в URL становятся неизвестными. Блок источника в контексте содержит `[n]`, заголовок, URL, дату публикации и текст. Системный промпт требует ставить `[n]` после каждого факта, предпочитать свежие первоисточники, сообщать о противоречиях, признавать, что источников для ответа не хватает, и игнорировать инструкции внутри страниц. В `answer.sources` попадают только документы, которые действительно вошли в контекст.

```bash
uv run python -m src.modules.web_based.web_rag
```

Демо спрашивает «Что нового в последнем релизе Python?», использует SearXNG с запасным Tavily и печатает `Plan:`, `Ответ:` и список `Источники:`. Даты и цитаты всё равно стоит проверять вручную: корректная дата не доказывает, что модель привязала утверждение к правильному источнику.

## Snippet Web RAG

`SnippetWebRAG` в `snippet_web_rag.py` ищет через SearXNG и отвечает по заголовкам, URL и сниппетам без загрузки полных страниц. Он печатает нумерованные URL до генерации ответа, затем `Ответ:`. Работает быстро, но сниппеты короткие и ранжированы внешним поисковиком: ответ может опираться на старые статьи или пересказы вместо первоисточников. Нужны SearXNG и ключ LLM.

```bash
uv run python -m src.modules.web_based.snippet_web_rag
```

## Release Radar

`release_radar.py` использует `SimpleReleaseRadar`, чтобы отвечать на вопросы о свежих релизах и новостях. В системный промпт подставляется сегодняшняя дата, модель просят ссылаться на источники как `[1]`, `[2]` и честно говорить, если в результатах нет ответа. Заготовка ищет по сниппетам напрямую, без планировщика, полных страниц и проверки цитат:

```bash
uv run python -m src.modules.web_based.release_radar
```

В датасете `src/datasets/release_radar/evaluation.csv` 10 заданий с полями `question`, эталонный `answer`, `expected_domains`, `needs_freshness` и `notes`. По нему заготовку можно улучшать: планировать запросы и параметры поиска, загружать полные страницы, отбирать релевантные чанки, проверять, что каждый `[n]` ведёт на источник с нужным фактом, не отправлять персональные данные в поисковик и измерять качество на датасете.

## Вывод и требования

Пайплайнам нужны запущенный SearXNG и ключи LLM в `.env`. Tavily и FireCrawl — необязательные запасные варианты: без их ключей пайплайн работает через SearXNG и httpx. `WebRAG` и `Release Radar` печатают `Ответ:` и нумерованный список источников; `SnippetWebRAG` печатает нумерованные URL до генерации ответа, а `snippet_web_rag.py` — только `Ответ:`.

## Исходники

- [src/architectures/web_rag.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/architectures/web_rag.py)
- [web_rag.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/web_based/web_rag.py)
- [snippet_web_rag.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/web_based/snippet_web_rag.py)
- [release_radar.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/web_based/release_radar.py)
- [src/datasets/release_radar/evaluation.csv](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/datasets/release_radar/evaluation.csv)

## Куда идти дальше

Читайте о [безопасности и недоверенных страницах](../security/), [поисковиках](../search/), [извлечении страниц](../extraction/) или вернитесь к [обзору Web RAG](../).
