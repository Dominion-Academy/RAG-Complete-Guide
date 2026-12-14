from src.components.content_extractors import TrafilaturaContentExtractor
from src.components.page_fetchers import HttpxPageFetcher, PlaywrightPageFetcher
from src.components.url_guard import UrlGuard


URL = "https://quotes.toscrape.com/js/"

url_guard = UrlGuard()
extractor = TrafilaturaContentExtractor()
for fetcher in (
    HttpxPageFetcher(url_guard=url_guard),
    PlaywrightPageFetcher(url_guard=url_guard),
):
    pages = fetcher.fetch_many([URL])
    document = extractor.extract(pages[0]) if pages else None
    text = document.text if document else ""
    print(f"\n=== {type(fetcher).__name__}: страниц={len(pages)}, текста={len(text)} символов")
    print(text[:500] if text else "пусто")
