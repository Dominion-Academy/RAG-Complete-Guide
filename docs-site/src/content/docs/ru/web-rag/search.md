---
title: "Поисковики и планирование запросов для Web RAG в Python"
description: "Сравниваем SearXNG, Serper, Tavily и TinyFish, параметры SearchOptions, свежесть, домены и язык, а также запускаем демо LLM-планировщика поиска."
---

Ответ из веба начинается с хороших запросов и подходящего поисковика. На этой странице разобраны `SearchOptions`, четыре поисковика из репозитория, запасной поиск и `LLMSearchPlanner`, который превращает разговорный вопрос в поисковые запросы.

## Поисковики и параметры

`SearchOptions` из `src/components/web_searchers.py` хранит параметры запроса к провайдеру: `max_results`, `time_range` (`day`, `week`, `month` или `year`), `language`, `country`, `include_domains`, `exclude_domains` и `topic` (`general` или `news`). Провайдеры передают их по-разному:

- **SearXNG** работает локально и не требует ключа. Понимает `time_range`, `categories=news/general`, пару язык-страна и операторы `site:` / `-site:` для списков доменов. Параметра числа результатов у него нет: код сам обрезает список до `max_results`. Когда движки блокируют запрос, SearXNG часто отвечает HTTP 200 с пустым списком, и запасной поисковик считает это неудачей.
- **Serper** (Google SERP API) использует заголовок `X-API-KEY`, выбирает `/search` или `/news`, переводит `time_range` в `tbs=qdr:...`, `language` в `hl` и `country` в `gl`. Он возвращает сниппеты и блоки вроде `answerBox` и `knowledgeGraph`, но без текста страниц.
- **Tavily** работает с Bearer-ключом и возвращает результаты поиска, при желании с полным текстом страницы в `raw_content` в формате markdown, датой публикации, темой, доменами, периодом и страной. Если `raw_content` уже есть, пайплайну не нужно загружать страницу заново.
- **TinyFish** использует `X-API-Key`, переводит период в `recency_minutes`, поддерживает списки доменов, язык и местоположение, но не отдаёт текст страницы; даты бывают ISO и относительными вроде `6 days ago`.
- **`FallbackWebSearcher`** перебирает поисковики по очереди: исключение или пустая выдача переводят к следующему, ошибка возникает только когда не справился никто. Сначала ставьте дешёвый или свой провайдер, платные API — после него.

## Планирование запроса

`LLMSearchPlanner` превращает вопрос в JSON-план из 1–3 коротких поисковых запросов и полей `time_range`, `topic`, `include_domains`. Промпт просит использовать язык лучших источников, заменять относительные даты точными, указывать авторитетные домены, когда они очевидны, и убирать персональные данные из запросов. В разобранном плане один общий `SearchOptions` на все запросы, а `language` и `country` не задаются: язык источников определяет текст запроса. Если ответ не удалось разобрать, планировщик возвращается к исходному вопросу с настройками по умолчанию (`max_queries=3`, `max_results=5`).

- Фильтр свежести нужен только вопросам о недавних событиях: `week` на вопросе о релизе четырёхмесячной давности вернёт пустую или нерелевантную выдачу. Вопросу «как работает GIL» нужны старые объяснения, а не новости недели.
- Слишком узкий белый список доменов тоже может спрятать ответ. Используйте его, когда первоисточник известен, например `python.org`.
- Язык поиска не равен языку ответа: ищите на английском по первоисточникам, отвечайте на языке пользователя.

Операторы доменов для SearXNG и Serper собирает `apply_domain_operators`: домены из `include_domains` становятся условиями `site:`, объединёнными через `OR` в скобках, а `exclude_domains` — условиями `-site:`. Tavily и TinyFish принимают списки доменов своими параметрами.

Демо планировщика использует `SerperSearcher` и спрашивает «Как работает GIL?», печатая план и URL результатов с датами публикации; ему нужны `SERPER_API_KEY` и ключ LLM:

```bash
uv run python -m src.modules.web_based.search_planner
```

## Исходники

- [src/components/web_searchers.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/components/web_searchers.py)
- [src/components/search_planners.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/components/search_planners.py)
- [search_planner.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/web_based/search_planner.py)
- [infra/searxng/settings.yml](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/infra/searxng/settings.yml)

## Куда идти дальше

Читайте о [загрузке и извлечении страниц](../extraction/), [пайплайнах Web RAG](../pipelines/) или вернитесь к [обзору Web RAG](../).
