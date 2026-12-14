from abc import ABC, abstractmethod
import logging

import httpx

from src.components.content_extractors import BaseContentExtractor, WebDocument
from src.components.page_fetchers import BasePageFetcher
from src.components.url_guard import UrlGuard


logger = logging.getLogger(__name__)


class BaseWebLoader(ABC):
    @abstractmethod
    def load(self, urls: list[str]) -> list[WebDocument]:
        pass


class WebLoader(BaseWebLoader):
    def __init__(self, fetcher: BasePageFetcher, extractor: BaseContentExtractor, min_text_chars: int = 500) -> None:
        self._fetcher = fetcher
        self._extractor = extractor
        self._min_text_chars = min_text_chars

    def load(self, urls: list[str]) -> list[WebDocument]:
        documents = []
        for page in self._fetcher.fetch_many(urls):
            try:
                document = self._extractor.extract(page)
            except Exception as error:
                logger.warning("Content extractor %s failed for %s: %s", type(self._extractor).__name__, page.url, error)
                continue
            if document is not None and len(document.text) >= self._min_text_chars:
                documents.append(document)
        return documents


class FireCrawlLoader(BaseWebLoader):
    def __init__(self, api_key: str, timeout: float = 90.0, url_guard: UrlGuard | None = None) -> None:
        self._client = httpx.Client(
            base_url="https://api.firecrawl.dev",
            headers={"Authorization": f"Bearer {api_key}"},
            timeout=timeout,
        )
        self._url_guard = url_guard

    def _scrape(self, url: str) -> WebDocument | None:
        if self._url_guard and not self._url_guard.is_allowed(url):
            return None
        try:
            response = self._client.post(
                "/v2/scrape",
                json={"url": url, "formats": ["markdown"], "onlyMainContent": True},
            )
        except httpx.HTTPError:
            return None
        if response.status_code != 200:
            return None
        try:
            payload = response.json()
        except ValueError:
            return None
        if not payload.get("success", True):
            return None
        data = payload.get("data", {})
        metadata = data.get("metadata", {})
        title = metadata.get("title") or ""
        if isinstance(title, list):
            title = title[0] if title else ""
        text = data.get("markdown") or ""
        if not text:
            return None
        return WebDocument(url=url, title=title, text=text, published_at=metadata.get("publishedTime"))

    def load(self, urls: list[str]) -> list[WebDocument]:
        documents = [self._scrape(url) for url in urls]
        return [document for document in documents if document is not None]


class OllamaWebLoader(BaseWebLoader):
    def __init__(self, api_key: str, timeout: float = 60.0, url_guard: UrlGuard | None = None) -> None:
        self._client = httpx.Client(
            base_url="https://ollama.com",
            headers={"Authorization": f"Bearer {api_key}"},
            timeout=timeout,
        )
        self._url_guard = url_guard

    def _fetch(self, url: str) -> WebDocument | None:
        if self._url_guard and not self._url_guard.is_allowed(url):
            return None
        try:
            response = self._client.post("/api/web_fetch", json={"url": url})
        except httpx.HTTPError:
            return None
        if response.status_code != 200:
            return None
        try:
            payload = response.json()
        except ValueError:
            return None
        text = payload.get("content") or ""
        if not text:
            return None
        return WebDocument(url=url, title=payload.get("title") or "", text=text)

    def load(self, urls: list[str]) -> list[WebDocument]:
        documents = [self._fetch(url) for url in urls]
        return [document for document in documents if document is not None]


class FallbackWebLoader(BaseWebLoader):
    def __init__(self, loaders: list[BaseWebLoader], url_guard: UrlGuard | None = None) -> None:
        self._loaders = loaders
        self._url_guard = url_guard

    def load(self, urls: list[str]) -> list[WebDocument]:
        allowed_urls = list(dict.fromkeys(url for url in urls if self._url_guard is None or self._url_guard.is_allowed(url)))
        documents: dict[str, WebDocument] = {}
        for loader in self._loaders:
            pending = [url for url in allowed_urls if url not in documents]
            if not pending:
                break
            try:
                loaded_documents = loader.load(pending)
            except Exception as error:
                logger.warning("Web loader %s failed: %s", type(loader).__name__, error)
                continue
            for document in loaded_documents:
                documents[document.url] = document
        return [documents[url] for url in allowed_urls if url in documents]
