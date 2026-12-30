---
title: "Загрузка и извлечение веб-страниц для RAG на Python"
description: "Сравниваем httpx, Playwright, BeautifulSoup, Trafilatura и FireCrawl, разбираем запасные загрузчики и min_text_chars, запускаем демо и chunk_rerank."
---

Поиск возвращает URL и сниппеты, а не чистый текст. На этой странице описано, как репозиторий скачивает страницы, извлекает основной контент, обрабатывает JavaScript и переключается между способами, если страница не дала полезного текста.

## Способы загрузки и извлечения

| Способ | Скорость | Цена | JavaScript |
|---|---|---|---|
| httpx + Trafilatura | Быстро | Бесплатно | Нет |
| Playwright + Trafilatura | Медленно, память браузера | Бесплатно | Да |
| FireCrawl + markdown | Зависит от сервиса | Платно за страницу | Да |

- **Загрузчики страниц** (`page_fetchers.py`): `HttpxPageFetcher` скачивает HTML параллельно через семафор (`max_concurrency=5`), берёт только статус 200 и HTML-типы, следует редиректам и отбрасывает тела больше `max_bytes=3_000_000`. `PlaywrightPageFetcher` рендерит JavaScript-страницы в headless Chromium, блокирует картинки, медиа и шрифты, ждёт `networkidle` и возвращает HTML после выполнения скриптов.
- **Извлекатели** (`content_extractors.py`): `BS4ContentExtractor` удаляет script, style, навигацию, шапку, подвал и похожие теги, затем берёт `article`, `main` или `body`; на известном аккуратном сайте это работает хорошо, на произвольной выдаче собирает шум. `TrafilaturaContentExtractor` извлекает основной текст в markdown, сохраняет таблицы и читает заголовок и дату из метаданных.
- **FireCrawlLoader** вызывает `POST /v2/scrape` с `formats=["markdown"]` и `onlyMainContent=true`: это платный способ получить чистый markdown с динамической страницы без собственного браузера.
- **WebLoader** соединяет загрузчик и извлекатель и отбрасывает документы короче `min_text_chars=500`. Для одностраничных приложений это важно: httpx получает HTML-каркас со статусом 200 и почти без текста, поэтому он не считается успехом и очередь доходит до Playwright. Повышение порога отправляет в браузер и платный FireCrawl больше обычных коротких страниц.
- **FallbackWebLoader** убирает дубли URL с сохранением порядка; каждый следующий загрузчик получает только те адреса, которых ещё нет, а ошибка одного загрузчика не останавливает цепочку.

## Демо и результаты

В запуске из курса `compare_extractors.py` вернул около 14,7 тыс. символов через BS4 вместе с навигацией и около 400 символов основного текста через Trafilatura на странице документации Python. `demo_loaders.py` скачал статическую страницу Python через httpx и отрисовал страницу с цитатами через Playwright: из SPA через httpx извлеклось ноль символов, а Playwright дал около 1 080 символов. Точные размеры и время зависят от живой страницы и сети.

`chunk_rerank.py` показывает, зачем отбирать части страницы: он режет страницу Python 3.13 «What's new» на чанки по 1500 символов с перекрытием 150, ранжирует BM25 по запросу `"mobile platforms support"` и собирает контекст на 8000 символов из лучших чанков в порядке страницы. Нужные термины находятся далеко за первыми 8000 символами, поэтому отбор чанков выигрывает у обрезки начала страницы.

```bash
uv run python -m src.modules.web_based.demo_fetchers
uv run python -m src.modules.web_based.compare_extractors
uv run python -m src.modules.web_based.demo_playwright
uv run python -m src.modules.web_based.demo_loaders
uv run python -m src.modules.web_based.chunk_rerank
```

`demo_playwright.py` требует Chromium (`uv run playwright install chromium`); демо нужен доступ в интернет. `demo_fetchers.py` включает страницу 404 и PDF, чтобы показать, как выглядят ошибки. `demo_loaders.py` пробует httpx с Trafilatura, Playwright с Trafilatura и FireCrawl, а затем объединяет их в `FallbackWebLoader`.

## Исходники

- [src/components/page_fetchers.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/components/page_fetchers.py)
- [src/components/content_extractors.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/components/content_extractors.py)
- [src/components/web_loaders.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/components/web_loaders.py)
- [demo_fetchers.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/web_based/demo_fetchers.py)
- [compare_extractors.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/web_based/compare_extractors.py)
- [demo_playwright.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/web_based/demo_playwright.py)
- [demo_loaders.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/web_based/demo_loaders.py)
- [chunk_rerank.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/web_based/chunk_rerank.py)

## Куда идти дальше

Читайте о [пайплайнах Web RAG](../pipelines/), [безопасности и недоверенных страницах](../security/) или вернитесь к [обзору Web RAG](../).
