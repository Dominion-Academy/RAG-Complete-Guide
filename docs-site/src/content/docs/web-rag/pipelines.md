---
title: "Web RAG pipelines: Snippet, full Web RAG and Release Radar"
description: "Run the three web pipelines: snippet answers, the full WebRAG with page budgets and date checks, and the Release Radar starter with its dataset."
---

The repository has three levels of web RAG. All of them put numbered sources into the prompt and use the current date so the model does not rely on its training cut-off. They differ in how much of the web they read before answering.

## Full Web RAG

`WebRAG` in `src/architectures/web_rag.py` uses `max_pages=5`, `max_chars_per_page=8000` and `max_total_chars=30000` by default. It interleaves results from the planned queries by rank, normalizes URLs (lowercase host without `www.`, path without trailing slash, removes `utm_*` parameters and fragments), deduplicates and truncates to `max_pages`. Results that already carry `content`, such as Tavily `raw_content`, are not loaded again; if loading fails, the snippet is used as fallback.

Publication dates pass through `sanitize_published_at`: dates in the future, before 2000, older than 15 years or contradicting a year in the URL become unknown. The context block for each source has `[n]`, title, URL, publication date and text. The system prompt requires citing `[n]` after each fact, preferring recent primary sources, reporting contradictions, admitting when sources lack the answer and ignoring instructions inside pages. `answer.sources` contains only the documents that actually entered the context.

```bash
uv run python -m src.modules.web_based.web_rag
```

The demo asks "Что нового в последнем релизе Python?", uses SearXNG with Tavily as fallback and prints `Plan:`, `Ответ:` and an `Источники:` list. Dates and citations still deserve a manual check: a valid date does not prove that the model attached a claim to the right source.

## Snippet Web RAG

`SnippetWebRAG` in `snippet_web_rag.py` searches with SearXNG and answers from titles, URLs and snippets without loading full pages. It prints numbered URLs before generating the answer and then `Ответ:`. It is fast, but snippets are short and ranked by an external search engine: answers may rely on old articles or secondary retellings instead of primary documentation. It needs SearXNG and LLM credentials.

```bash
uv run python -m src.modules.web_based.snippet_web_rag
```

## Release Radar

`release_radar.py` uses `SimpleReleaseRadar` to answer questions about recent releases and news. The system prompt includes today's date and asks the model to cite sources as `[1]`, `[2]` and to admit when the results do not contain the answer. The starter searches snippets directly without a planner, full pages or citation checks:

```bash
uv run python -m src.modules.web_based.release_radar
```

The dataset `src/datasets/release_radar/evaluation.csv` has 10 tasks with `question`, reference `answer`, `expected_domains`, `needs_freshness` and `notes`. Use it to improve the starter: plan queries and search parameters, load full pages, select relevant chunks, verify that every `[n]` points to a source that contains the fact, avoid sending personal data to search providers, and measure results on the dataset.

## Outputs and requirements

The pipelines need a running SearXNG and LLM credentials in `.env`. Tavily and FireCrawl are optional fallbacks: without their keys the pipeline still works through SearXNG and httpx. `WebRAG` and `Release Radar` print `Ответ:` followed by a numbered source list; `SnippetWebRAG` prints numbered URLs before generating the answer, and `snippet_web_rag.py` prints only `Ответ:`.

## Source files

- [src/architectures/web_rag.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/architectures/web_rag.py)
- [web_rag.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/web_based/web_rag.py)
- [snippet_web_rag.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/web_based/snippet_web_rag.py)
- [release_radar.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/web_based/release_radar.py)
- [src/datasets/release_radar/evaluation.csv](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/datasets/release_radar/evaluation.csv)

## Where to go next

Read [security and untrusted pages](../security/), [search providers](../search/), [page extraction](../extraction/), or return to the [Web RAG overview](../).
