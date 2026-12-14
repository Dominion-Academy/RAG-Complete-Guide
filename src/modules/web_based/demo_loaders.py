import time

from src.components.content_extractors import TrafilaturaContentExtractor
from src.components.page_fetchers import HttpxPageFetcher, PlaywrightPageFetcher
from src.components.url_guard import UrlGuard
from src.components.web_loaders import FallbackWebLoader, FireCrawlLoader, OllamaWebLoader, WebLoader
from src.settings import settings


URLS = [
    "https://docs.python.org/3/whatsnew/3.13.html",
    "https://quotes.toscrape.com/js/",
]

url_guard = UrlGuard()
loaders = [
    (
        "httpx + Trafilatura",
        WebLoader(HttpxPageFetcher(url_guard=url_guard), TrafilaturaContentExtractor()),
    ),
    (
        "Playwright + Trafilatura",
        WebLoader(PlaywrightPageFetcher(url_guard=url_guard), TrafilaturaContentExtractor()),
    ),
    ("FireCrawl", FireCrawlLoader(settings.firecrawl.API_KEY, url_guard=url_guard)),
    ("Ollama web_fetch", OllamaWebLoader(settings.ollama.API_KEY, url_guard=url_guard)),
]

for name, loader in loaders:
    print(f"\n=== {name}")
    for url in URLS:
        started = time.perf_counter()
        documents = loader.load([url])
        elapsed = time.perf_counter() - started
        if documents:
            document = documents[0]
            preview = document.text[:200].replace("\n", " ")
            print(
                f"  ok   {url}: {len(document.text)} символов, {elapsed:.2f} с, "
                f"title={document.title!r}, published={document.published_at!r}"
            )
            print(f"       {preview}")
        else:
            print(f"  пусто {url} ({elapsed:.2f} с)")

print("\n=== FallbackWebLoader")
fallback = FallbackWebLoader([loader for _, loader in loaders], url_guard=url_guard)
started = time.perf_counter()
documents = fallback.load(URLS)
print(f"получено {len(documents)} из {len(URLS)} за {time.perf_counter() - started:.2f} с")
for document in documents:
    print(f"  {document.url}: {len(document.text)} символов, title={document.title!r}")
