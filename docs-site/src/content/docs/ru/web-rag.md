---
title: "Web RAG: поиск в интернете, извлечение страниц и источники"
description: "Web RAG поверх живого веб-поиска: планирование запросов, SearXNG, Serper и Tavily, безопасная загрузка страниц, отбор чанков и три пайплайна."
---

Web RAG отвечает на вопросы по свежей информации из интернета. Система планирует поисковые запросы, находит страницы, извлекает чистый текст, выбирает релевантные фрагменты и передаёт их LLM вместе с нумерованными источниками и датами. Такой поиск дороже поиска по локальному векторному индексу: каждый вопрос добавляет вызовы LLM, обращения к поисковику и загрузку страниц. Зато ответ опирается на свежие факты, которых нет в статической базе.

## Подготовка

Для части примеров нужны поисковый сервер и браузер для страниц с JavaScript:

```bash
docker compose up -d searxng
uv run playwright install chromium
```

Укажите `SEARXNG_BASE_URL=http://localhost:8080` в `.env`. Демо также используют `LLM_BASE_URL`, `LLM_MODEL` и `LLM_API_KEY`; необязательные ключи — `SERPER_API_KEY` для демо планировщика, `TAVILY_API_KEY` для запасного поисковика, `FIRECRAWL_API_KEY` для загрузчика FireCrawl и `TINYFISH_API_KEY` для `TinyFishSearcher`. Примерам, которые скачивают реальные URL, нужен доступ в интернет.

`infra/searxng/settings.yml` включает JSON-вывод через `search.formats: [html, json]` и отключает ограничитель ботов (`limiter: false`) для единственного локального клиента. Без `json` в форматах запрос с `format=json` получает `403 Forbidden`. Проверить сервис можно по `http://localhost:8080/search?q=python&format=json`.

## Как устроен пайплайн

```mermaid
flowchart LR
  Q["Вопрос"] --> P["LLMSearchPlanner"]
  P --> S["Веб-поиск"]
  S --> D["Нормализация и дедупликация URL"]
  D --> L["FallbackWebLoader"]
  L --> T["Чистый текст страниц"]
  T --> C["Контекст с номерами"]
  C --> G["Ответ LLM"]
  G --> A["Ответ и источники"]
```

`WebRAG` собирает четыре части: планировщик превращает вопрос в запросы и параметры поиска; поисковик возвращает URL, сниппеты и даты; загрузчик скачивает страницы и извлекает чистый текст; генератор собирает нумерованный контекст в пределах лимита символов и просит LLM ссылаться на источники. Tavily может вернуть полный текст в `raw_content`, и тогда страницу загружать не нужно. Даты публикации проходят санитизацию, а в `answer.sources` попадают только документы, которые действительно вошли в контекст.

## Разделы модуля

- [Поисковики и планирование запросов](./search/): SearXNG, Serper, Tavily и TinyFish, `SearchOptions`, свежесть, язык, домены и `LLMSearchPlanner`.
- [Загрузка и извлечение страниц](./extraction/): httpx и Playwright, BeautifulSoup и Trafilatura, FireCrawl, запасные загрузчики, `min_text_chars` и ранжирование чанков.
- [Пайплайны и демо](./pipelines/): Snippet Web RAG, бюджет и промпты полного `WebRAG`, Release Radar, команды и ожидаемый вывод.
- [Безопасность и недоверенные страницы](./security/): защита от SSRF через `UrlGuard`, редиректы, DNS rebinding, robots.txt, приватные запросы и промпт-инъекции.

## Команды

```bash
uv run python -m src.modules.web_based.search_planner
uv run python -m src.modules.web_based.demo_fetchers
uv run python -m src.modules.web_based.compare_extractors
uv run python -m src.modules.web_based.demo_playwright
uv run python -m src.modules.web_based.demo_loaders
uv run python -m src.modules.web_based.chunk_rerank
uv run python -m src.modules.web_based.snippet_web_rag
uv run python -m src.modules.web_based.web_rag
uv run python -m src.modules.web_based.release_radar
```

## Исходники

- [src/architectures/web_rag.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/architectures/web_rag.py)
- [src/modules/web_based/web_rag.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/web_based/web_rag.py)

## Куда идти дальше

Последний раздел посвящён [мета-архитектурам](../meta-architectures/): адаптивному, корректирующему, итеративному, агентному и самопроверяющему RAG.
