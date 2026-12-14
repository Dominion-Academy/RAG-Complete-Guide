from src.components.content_extractors import BS4ContentExtractor, TrafilaturaContentExtractor
from src.components.page_fetchers import HttpxPageFetcher
from src.components.url_guard import UrlGuard


URL = "https://docs.python.org/3/whatsnew/index.html"

pages = HttpxPageFetcher(url_guard=UrlGuard()).fetch_many([URL])
print(f"HTML: {len(pages[0].html) if pages else 0} символов")
for extractor in (BS4ContentExtractor(), TrafilaturaContentExtractor()):
    document = extractor.extract(pages[0]) if pages else None
    print(f"\n=== {type(extractor).__name__}: {len(document.text) if document else 0} символов")
    print(document.text[:1500] if document else "пусто")
