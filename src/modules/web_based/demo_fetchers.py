from src.components.page_fetchers import HttpxPageFetcher
from src.components.url_guard import UrlGuard


URLS = [
    "https://docs.python.org/3/whatsnew/3.13.html",
    "https://quotes.toscrape.com/js/",
    "https://www.w3.org/WAI/ER/tests/xhtml/testfiles/resources/pdf/dummy.pdf",
    "https://docs.python.org/3/this-page-does-not-exist.html",
]

fetcher = HttpxPageFetcher(url_guard=UrlGuard())
pages = {page.url: page for page in fetcher.fetch_many(URLS)}
for url in URLS:
    page = pages.get(url)
    if page is None:
        print(f"пропущено  {url}")
        continue
    print(f"загружено  {url}")
    print(f"           final_url={page.final_url} status={page.status_code} html={len(page.html)} символов")
