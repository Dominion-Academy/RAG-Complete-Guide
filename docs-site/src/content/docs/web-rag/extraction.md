---
title: "Web page fetching and content extraction for RAG in Python"
description: "Compare httpx, Playwright, BeautifulSoup, Trafilatura and FireCrawl, understand fallback loaders and min_text_chars, and run the extraction demos."
---

Search returns URLs and snippets, not clean text. This page covers how the repository fetches pages, extracts the main content, handles JavaScript and falls back between methods when a page gives no useful text.

## Fetching and extraction methods

| Method | Speed | Cost | JavaScript |
|---|---|---|---|
| httpx + Trafilatura | Fast | Free | No |
| Playwright + Trafilatura | Slow, browser memory | Free | Yes |
| FireCrawl + markdown | Depends on service | Paid per page | Yes |

- **Page fetchers** (`page_fetchers.py`): `HttpxPageFetcher` loads HTML concurrently with a semaphore (`max_concurrency=5`), keeps only status 200 and HTML content types, follows redirects and drops bodies above `max_bytes=3_000_000`. `PlaywrightPageFetcher` renders JavaScript pages in headless Chromium, blocks images, media and fonts, waits for `networkidle` and returns the rendered HTML.
- **Extractors** (`content_extractors.py`): `BS4ContentExtractor` removes script, style, navigation, header, footer and similar tags, then takes `article`, `main` or `body`; it works well on a known, clean site and collects noise on arbitrary pages. `TrafilaturaContentExtractor` extracts the main text as Markdown, keeps tables and reads title and date from metadata.
- **FireCrawlLoader** calls `POST /v2/scrape` with `formats=["markdown"]` and `onlyMainContent=true`; this is a hosted way to get clean Markdown from dynamic pages.
- **WebLoader** combines a fetcher and extractor and drops documents shorter than `min_text_chars=500`. This matters for single-page apps: httpx receives an HTML shell with 200 status but almost no text, so it does not count as a success and the next loader, Playwright, gets the URL. Raising the threshold sends more normal short pages to the browser and paid FireCrawl calls.
- **FallbackWebLoader** deduplicates URLs and keeps their order; each loader receives only URLs that are still missing, and errors in one loader do not stop the chain.

## Demos and results

In a course run `compare_extractors.py` returned about 14.7k characters with BS4 including navigation and about 400 characters of main text with Trafilatura on the Python documentation page. `demo_loaders.py` loaded a static Python page with httpx and rendered a JavaScript quotes page with Playwright: httpx got zero extracted text from the SPA while Playwright produced about 1,080 characters. Exact sizes and timings depend on the live page and network.

`chunk_rerank.py` shows why page selection matters: it splits the Python 3.13 "What's new" page into 1500-character chunks with 150 characters of overlap, ranks chunks with BM25 for `"mobile platforms support"` and builds an 8000-character context from the best chunks in page order. The needed terms appear far beyond the first 8000 characters, so selecting chunks beats truncating the page.

```bash
uv run python -m src.modules.web_based.demo_fetchers
uv run python -m src.modules.web_based.compare_extractors
uv run python -m src.modules.web_based.demo_playwright
uv run python -m src.modules.web_based.demo_loaders
uv run python -m src.modules.web_based.chunk_rerank
```

`demo_playwright.py` needs Chromium (`uv run playwright install chromium`); the demos need internet access. `demo_fetchers.py` includes a 404 page and a PDF to show how failures look. `demo_loaders.py` tries httpx with Trafilatura, Playwright with Trafilatura and FireCrawl, then combines them in `FallbackWebLoader`.

## Source files

- [src/components/page_fetchers.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/components/page_fetchers.py)
- [src/components/content_extractors.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/components/content_extractors.py)
- [src/components/web_loaders.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/components/web_loaders.py)
- [demo_fetchers.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/web_based/demo_fetchers.py)
- [compare_extractors.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/web_based/compare_extractors.py)
- [demo_playwright.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/web_based/demo_playwright.py)
- [demo_loaders.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/web_based/demo_loaders.py)
- [chunk_rerank.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/web_based/chunk_rerank.py)

## Where to go next

See [Web RAG pipelines](../pipelines/), [security and untrusted pages](../security/), or return to the [Web RAG overview](../).
