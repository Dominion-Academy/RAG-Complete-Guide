---
title: "Web RAG: live search, page extraction and cited answers"
description: "Build RAG over live web search: plan queries, search with SearXNG, Serper or Tavily, fetch and extract pages safely, rank chunks and run three pipelines."
---

Web RAG answers questions from the live internet. The system plans search queries, finds pages, extracts clean text, selects relevant fragments and passes them to an LLM with numbered sources and dates. It costs more than search over a local vector index: each question makes extra LLM and search calls and loads real pages. The reward is freshness and facts that are absent from a static knowledge base.

## Preparation

Some examples need a search server and a browser for JavaScript pages:

```bash
docker compose up -d searxng
uv run playwright install chromium
```

Set `SEARXNG_BASE_URL=http://localhost:8080` in `.env`. The demos also use `LLM_BASE_URL`, `LLM_MODEL` and `LLM_API_KEY`; optional keys are `SERPER_API_KEY` for the search planner demo, `TAVILY_API_KEY` for the fallback searcher, `FIRECRAWL_API_KEY` for the FireCrawl loader and `TINYFISH_API_KEY` for `TinyFishSearcher`. Examples that fetch real URLs need internet access.

`infra/searxng/settings.yml` turns on JSON output with `search.formats: [html, json]` and disables the bot limiter (`limiter: false`) for the single local client. Without `json` in formats, a request with `format=json` returns `403 Forbidden`. Check the service with `http://localhost:8080/search?q=python&format=json`.

## How the pipeline works

```mermaid
flowchart LR
  Q["Question"] --> P["LLMSearchPlanner"]
  P --> S["Web searcher"]
  S --> D["URL normalization and dedup"]
  D --> L["FallbackWebLoader"]
  L --> T["Clean page text"]
  T --> C["Numbered context"]
  C --> G["LLM answer"]
  G --> A["Answer with sources"]
```

`WebRAG` combines four parts: a search planner turns the question into queries and search options; a searcher returns URLs, snippets and dates; a loader fetches pages and extracts clean text; the answer generator builds a numbered context within a character budget and asks the LLM to cite sources. Tavily can return full page text in `raw_content`, so those results skip fetching. Publication dates pass through sanitization, and only documents that actually enter the context appear in `answer.sources`.

## Explore the module

- [Search providers and query planning](./search/): SearXNG, Serper, Tavily and TinyFish, `SearchOptions`, freshness, language, domains and `LLMSearchPlanner`.
- [Page fetching and content extraction](./extraction/): httpx and Playwright fetchers, BeautifulSoup and Trafilatura, FireCrawl, fallback loaders, `min_text_chars` and chunk reranking.
- [Pipelines and demos](./pipelines/): Snippet Web RAG, the full `WebRAG` budget and prompts, Release Radar, commands and expected output.
- [Security and untrusted pages](./security/): SSRF protection with `UrlGuard`, redirects, DNS rebinding, robots.txt, private queries and prompt injection.

## Commands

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

## Source files

- [src/architectures/web_rag.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/architectures/web_rag.py)
- [src/modules/web_based/web_rag.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/web_based/web_rag.py)

## Where to go next

The final section covers [meta-architectures](../meta-architectures/): adaptive, corrective, iterative, agentic and self-checking RAG.
