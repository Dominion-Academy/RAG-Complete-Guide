---
title: "Web RAG: поиск в интернете для RAG на Python"
description: "RAG поверх живого веб-поиска: планирование запросов, SearXNG, загрузка и извлечение текста страниц, ранжирование чанков и три пайплайна."
---

Web RAG отвечает на вопросы по свежей информации из интернета. Система планирует поисковые запросы, находит страницы, извлекает чистый текст, выбирает релевантные фрагменты и передаёт их LLM вместе со ссылками на источники. На этой странице разобраны компоненты из `src/modules/web_based/` и три пайплайна, собранные из них.

## Подготовка

Части примеров нужны поисковый сервер и браузер для страниц с JavaScript:

```bash
docker compose up -d searxng
uv run playwright install chromium
```

Укажите `SEARXNG_BASE_URL=http://localhost:8080` в `.env`. Демо также используют `LLM_BASE_URL`, `LLM_MODEL` и `LLM_API_KEY`; необязательные провайдеры — `SERPER_API_KEY` для планировщика поиска, `TAVILY_API_KEY` для запасного поисковика и `FIRECRAWL_API_KEY` для загрузчика FireCrawl. Примерам, которые скачивают реальные URL, нужен доступ в интернет.

## Компоненты

- **Планировщик поиска** (`search_planner.py`) просит `LLMSearchPlanner` превратить вопрос в несколько поисковых запросов с параметрами, затем выполняет их через `SerperSearcher`. Скрипт печатает план и URL результатов с датами публикации. Нужны `SERPER_API_KEY` и ключ LLM.
- **Загрузчики страниц** (`demo_fetchers.py`) скачивают несколько URL через `HttpxPageFetcher` и `UrlGuard`, печатая статус, итоговый URL и размер HTML. Среди примеров есть страница 404 и PDF, чтобы показать, как выглядят ошибки.
- **Извлекатели контента** (`compare_extractors.py`) сравнивают `BS4ContentExtractor` и `TrafilaturaContentExtractor` на странице документации Python: оба возвращают текст, скрипт печатает его длину и начало.
- **Веб-загрузчики** (`demo_loaders.py`) объединяют загрузчик и извлекатель в `WebLoader`, пробуют `FireCrawlLoader` и показывают `FallbackWebLoader`, который перебирает загрузчики по очереди до первого успеха.
- **Playwright** (`demo_playwright.py`) сравнивает httpx и Playwright на `quotes.toscrape.com/js/`. Страница рисуется JavaScript: httpx получает мало текста, а Playwright рендерит страницу до извлечения.
- **Ранжирование чанков** (`chunk_rerank.py`) скачивает страницу Python 3.13 «What's new», режет её на чанки по 1500 символов с перекрытием 150, ранжирует BM25 по запросу "mobile platforms support" и собирает контекст на 8000 символов из лучших чанков. В запуске термины `mobile platforms`, `Android` и `iOS` есть в выбранном контексте, а в первых 8000 символах страницы `mobile platforms` отсутствует.

```bash
uv run python -m src.modules.web_based.search_planner
uv run python -m src.modules.web_based.demo_fetchers
uv run python -m src.modules.web_based.compare_extractors
uv run python -m src.modules.web_based.demo_playwright
uv run python -m src.modules.web_based.demo_loaders
uv run python -m src.modules.web_based.chunk_rerank
```

## Пайплайны

- **Snippet Web RAG** (`snippet_web_rag.py`) использует `SnippetWebRAG`: SearXNG отдаёт заголовки, URL и сниппеты, а LLM отвечает по сниппетам без загрузки полных страниц. Быстро, но ограничено тем, что есть в сниппетах.
- **Web RAG** (`web_rag.py`) — полный пайплайн: `LLMSearchPlanner` планирует запросы, `FallbackWebSearcher` перебирает SearXNG и Tavily, `FallbackWebLoader` пробует httpx с Trafilatura, Playwright с Trafilatura и FireCrawl, а `WebRAG` выдаёт ответ с нумерованными источниками.
- **Release Radar** (`release_radar.py`) использует `SimpleReleaseRadar`, чтобы отвечать на вопросы о свежих релизах и новостях. В системный промпт подставляется сегодняшняя дата, модель просят ссылаться на источники как `[1]`, `[2]` и честно говорить, если в результатах нет ответа.

```bash
uv run python -m src.modules.web_based.snippet_web_rag
uv run python -m src.modules.web_based.web_rag
uv run python -m src.modules.web_based.release_radar
```

Пайплайнам нужны запущенный SearXNG и ключи LLM. Tavily и FireCrawl — необязательные запасные варианты: без их ключей пайплайн продолжает работать через SearXNG и httpx. `WebRAG` и `Release Radar` печатают `Ответ:` с нумерованным списком источников; `SnippetWebRAG` печатает нумерованные URL до генерации ответа, а `snippet_web_rag.py` — только `Ответ:`.

## Исходники

- [search_planner.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/web_based/search_planner.py)
- [compare_extractors.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/web_based/compare_extractors.py)
- [demo_fetchers.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/web_based/demo_fetchers.py)
- [demo_loaders.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/web_based/demo_loaders.py)
- [demo_playwright.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/web_based/demo_playwright.py)
- [chunk_rerank.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/web_based/chunk_rerank.py)
- [snippet_web_rag.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/web_based/snippet_web_rag.py)
- [web_rag.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/web_based/web_rag.py)
- [release_radar.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/web_based/release_radar.py)
- [requirements.md](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/web_based/requirements.md)
- [src/architectures/web_rag.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/architectures/web_rag.py)
- [src/components/search_planners.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/components/search_planners.py)
- [src/components/content_extractors.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/components/content_extractors.py)
- [src/components/page_fetchers.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/components/page_fetchers.py)
- [src/components/web_loaders.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/components/web_loaders.py)
- [src/components/url_guard.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/components/url_guard.py)
- [src/components/web_searchers.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/components/web_searchers.py)

## Куда идти дальше

Последний раздел посвящён [мета-архитектурам](../meta-architectures/): адаптивному, корректирующему, итеративному, агентному и самопроверяющему RAG.
