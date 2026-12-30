---
title: "Web RAG: searching the web for RAG in Python"
description: "Build RAG over live web search: plan queries, search with SearXNG, fetch and extract pages, re-rank chunks and run snippet, full and release radar pipelines."
---

Web RAG answers questions from the live internet. The system plans search queries, finds pages, extracts clean text, selects relevant fragments and passes them to an LLM with links to the sources. This page walks through the components in `src/modules/web_based/` and the three pipelines built from them.

## Preparation

Some examples need a search server and a browser for JavaScript pages:

```bash
docker compose up -d searxng
uv run playwright install chromium
```

Set `SEARXNG_BASE_URL=http://localhost:8080` in `.env`. The demos also use the usual `LLM_BASE_URL`, `LLM_MODEL` and `LLM_API_KEY`; optional providers are `SERPER_API_KEY` for the search planner, `TAVILY_API_KEY` for the fallback searcher and `FIRECRAWL_API_KEY` for the FireCrawl loader. Examples that fetch real URLs need internet access.

## Components

- **Search planner** (`search_planner.py`) asks `LLMSearchPlanner` to turn a question into several search queries and options, then runs them through `SerperSearcher`. It prints the plan and the result URLs with publication dates. Needs `SERPER_API_KEY` and an LLM key.
- **Page fetchers** (`demo_fetchers.py`) fetch several URLs with `HttpxPageFetcher` and `UrlGuard`, printing status codes, final URLs and HTML sizes. It includes a 404 page and a PDF to show how failures look.
- **Content extractors** (`compare_extractors.py`) compare `BS4ContentExtractor` and `TrafilaturaContentExtractor` on the Python documentation page: both return text, and the script prints text length and a preview.
- **Web loaders** (`demo_loaders.py`) combine fetchers and extractors into `WebLoader`, tries `FireCrawlLoader` and shows `FallbackWebLoader`, which tries loaders in order until one succeeds.
- **Playwright** (`demo_playwright.py`) compares httpx and Playwright on `quotes.toscrape.com/js/`. The page is rendered by JavaScript: httpx receives little text, Playwright renders the page before extraction.
- **Chunk rerank** (`chunk_rerank.py`) fetches the Python 3.13 "What's new" page, splits it into 1500-character chunks with 150 characters of overlap, ranks chunks with BM25 for the query "mobile platforms support" and builds an 8000-character context from the best chunks. In a run the terms `mobile platforms`, `Android` and `iOS` are present in the selected context, while `mobile platforms` is missing from the first 8000 characters of the page.

```bash
uv run python -m src.modules.web_based.search_planner
uv run python -m src.modules.web_based.demo_fetchers
uv run python -m src.modules.web_based.compare_extractors
uv run python -m src.modules.web_based.demo_playwright
uv run python -m src.modules.web_based.demo_loaders
uv run python -m src.modules.web_based.chunk_rerank
```

## Pipelines

- **Snippet Web RAG** (`snippet_web_rag.py`) uses `SnippetWebRAG`: SearXNG returns titles, URLs and snippets, and the LLM answers from the snippets without loading full pages. Fast, but limited to what search snippets contain.
- **Web RAG** (`web_rag.py`) is the full pipeline: `LLMSearchPlanner` plans queries, `FallbackWebSearcher` tries SearXNG and Tavily, `FallbackWebLoader` tries httpx with Trafilatura, Playwright with Trafilatura and FireCrawl, and `WebRAG` produces an answer with numbered sources.
- **Release Radar** (`release_radar.py`) uses `SimpleReleaseRadar` to answer questions about recent releases and news. The system prompt includes today's date and asks the model to cite sources as `[1]`, `[2]` and to admit when the results do not contain the answer.

```bash
uv run python -m src.modules.web_based.snippet_web_rag
uv run python -m src.modules.web_based.web_rag
uv run python -m src.modules.web_based.release_radar
```

The pipelines need a running SearXNG and LLM credentials. Tavily and FireCrawl are optional fallbacks: without their keys the pipeline still works through SearXNG and httpx. `WebRAG` and `Release Radar` print `Ответ:` followed by a numbered source list; `SnippetWebRAG` prints numbered URLs before generating the answer, and `snippet_web_rag.py` prints only `Ответ:`.

## Source files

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

## Where to go next

The final section covers [meta-architectures](../meta-architectures/): adaptive, corrective, iterative, agentic and self-checking RAG.
