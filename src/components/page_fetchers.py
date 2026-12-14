from abc import ABC, abstractmethod
import asyncio
from dataclasses import dataclass

import httpx
from playwright.async_api import BrowserContext, Error as PlaywrightError, Route, async_playwright

from src.components.url_guard import BlockedUrlError, UrlGuard


@dataclass
class FetchedPage:
    url: str
    final_url: str
    status_code: int
    html: str


class BasePageFetcher(ABC):
    @abstractmethod
    def fetch_many(self, urls: list[str]) -> list[FetchedPage]:
        pass


class HttpxPageFetcher(BasePageFetcher):
    USER_AGENT = "Mozilla/5.0 (compatible; RAGCourseBot/1.0)"
    HTML_CONTENT_TYPES = ("text/html", "application/xhtml+xml")

    def __init__(
        self,
        timeout: float = 10.0,
        max_concurrency: int = 5,
        max_bytes: int = 3_000_000,
        url_guard: UrlGuard | None = None,
    ) -> None:
        self._timeout = timeout
        self._max_concurrency = max_concurrency
        self._max_bytes = max_bytes
        self._url_guard = url_guard

    async def _check_request(self, request: httpx.Request) -> None:
        if self._url_guard and not self._url_guard.is_allowed(str(request.url)):
            raise BlockedUrlError(str(request.url))

    async def _fetch(self, client: httpx.AsyncClient, semaphore: asyncio.Semaphore, url: str) -> FetchedPage | None:
        async with semaphore:
            try:
                response = await client.get(url)
            except (httpx.HTTPError, BlockedUrlError):
                return None
        content_type = response.headers.get("content-type", "").lower()
        if response.status_code != 200 or not any(t in content_type for t in self.HTML_CONTENT_TYPES):
            return None
        if len(response.content) > self._max_bytes:
            return None
        return FetchedPage(url=url, final_url=str(response.url), status_code=response.status_code, html=response.text)

    async def _fetch_all(self, urls: list[str]) -> list[FetchedPage]:
        semaphore = asyncio.Semaphore(self._max_concurrency)
        async with httpx.AsyncClient(
            timeout=self._timeout,
            follow_redirects=True,
            headers={"User-Agent": self.USER_AGENT},
            event_hooks={"request": [self._check_request]},
        ) as client:
            pages = await asyncio.gather(*(self._fetch(client, semaphore, url) for url in urls))
        return [page for page in pages if page is not None]

    def fetch_many(self, urls: list[str]) -> list[FetchedPage]:
        return asyncio.run(self._fetch_all(urls))


class PlaywrightPageFetcher(BasePageFetcher):
    BLOCKED_RESOURCES = {"image", "media", "font"}

    def __init__(
        self,
        timeout_ms: int = 20_000,
        max_concurrency: int = 3,
        wait_until: str = "networkidle",
        url_guard: UrlGuard | None = None,
    ) -> None:
        self._timeout_ms = timeout_ms
        self._max_concurrency = max_concurrency
        self._wait_until = wait_until
        self._url_guard = url_guard

    async def _route(self, route: Route) -> None:
        request = route.request
        blocked = self._url_guard is not None and not self._url_guard.is_allowed(request.url)
        if blocked or request.resource_type in self.BLOCKED_RESOURCES:
            await route.abort()
        else:
            await route.continue_()

    async def _fetch(self, context: BrowserContext, semaphore: asyncio.Semaphore, url: str) -> FetchedPage | None:
        async with semaphore:
            page = await context.new_page()
            try:
                response = await page.goto(url, wait_until=self._wait_until, timeout=self._timeout_ms)
                if response is None or response.status != 200:
                    return None
                return FetchedPage(url=url, final_url=page.url, status_code=response.status, html=await page.content())
            except PlaywrightError:
                return None
            finally:
                await page.close()

    async def _fetch_all(self, urls: list[str]) -> list[FetchedPage]:
        semaphore = asyncio.Semaphore(self._max_concurrency)
        async with async_playwright() as playwright:
            browser = await playwright.chromium.launch(headless=True)
            try:
                context = await browser.new_context(user_agent=HttpxPageFetcher.USER_AGENT)
                await context.route("**/*", self._route)
                pages = await asyncio.gather(*(self._fetch(context, semaphore, url) for url in urls))
            finally:
                await browser.close()
        return [page for page in pages if page is not None]

    def fetch_many(self, urls: list[str]) -> list[FetchedPage]:
        return asyncio.run(self._fetch_all(urls))
