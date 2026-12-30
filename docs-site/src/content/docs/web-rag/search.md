---
title: "Web search providers and query planning for Web RAG"
description: "Compare SearXNG, Serper, Tavily and TinyFish, map SearchOptions to each API, tune freshness, domains and language, and run the LLM search planner demo."
---

A web answer starts with good queries and the right search provider. This page covers `SearchOptions`, four providers from the repository, fallback search and the `LLMSearchPlanner` that turns a conversational question into search queries.

## Providers and options

`SearchOptions` in `src/components/web_searchers.py` holds the parameters sent to a provider: `max_results`, `time_range` (`day`, `week`, `month` or `year`), `language`, `country`, `include_domains`, `exclude_domains` and `topic` (`general` or `news`). Providers map them differently:

- **SearXNG** runs locally and needs no key. It accepts `time_range`, `categories=news/general`, language-country, and `site:` / `-site:` operators built from domain lists. It has no result-count parameter: the code slices the returned list to `max_results`. When upstream engines block a request, SearXNG often answers HTTP 200 with an empty list, and the fallback treats that as a failure.
- **Serper** (Google SERP API) uses `X-API-KEY`, chooses `/search` or `/news`, maps `time_range` to `tbs=qdr:...`, `language` to `hl` and `country` to `gl`. It returns snippets and blocks such as `answerBox` and `knowledgeGraph`, but no page text.
- **Tavily** uses a Bearer key and returns search results, optionally with `raw_content` in markdown, published dates, topic, domains, time range and a country name. When `raw_content` is present, the pipeline can answer from it without loading the page again.
- **TinyFish** uses `X-API-Key`, maps time ranges to `recency_minutes`, supports domain lists, language and location, but returns no page content; dates may be ISO or relative strings such as `6 days ago`.
- **`FallbackWebSearcher`** tries searchers in order; an exception or empty result moves to the next one, and an exception is raised only when all fail. Put the cheapest or self-hosted provider first and paid APIs after it.

## Planning the query

`LLMSearchPlanner` turns a question into a JSON plan with 1–3 short keyword queries plus `time_range`, `topic` and `include_domains`. The prompt asks for the language of the best sources, exact dates instead of relative expressions, authoritative domains when obvious, and removal of personal data from queries. The parsed plan has one shared `SearchOptions` for all queries and leaves `language` and `country` unset: the query text sets the source language. If the answer cannot be parsed, the planner falls back to the original question with default options (`max_queries=3`, `max_results=5`).

- Limit freshness to questions about recent events: a `week` filter on a question about a release four months old returns empty or irrelevant pages. A question about "how GIL works" needs older explanations, not last week's news.
- A narrow domain allowlist can hide the answer in the same way. Use it when the primary source is known, such as `python.org`.
- The search language is not the answer language: search in English for primary sources, answer in the user's language.

Domain operators are built for SearXNG and Serper by `apply_domain_operators`: `include_domains` become `site:` terms joined with `OR` in parentheses, `exclude_domains` become `-site:` terms. Tavily and TinyFish accept native domain lists instead.

The planner demo uses `SerperSearcher` and asks "Как работает GIL?", printing the plan and result URLs with publication dates; it needs `SERPER_API_KEY` and an LLM key:

```bash
uv run python -m src.modules.web_based.search_planner
```

## Source files

- [src/components/web_searchers.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/components/web_searchers.py)
- [src/components/search_planners.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/components/search_planners.py)
- [search_planner.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/web_based/search_planner.py)
- [infra/searxng/settings.yml](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/infra/searxng/settings.yml)

## Where to go next

Read about [page fetching and content extraction](../extraction/), [Web RAG pipelines](../pipelines/), or return to the [Web RAG overview](../).
