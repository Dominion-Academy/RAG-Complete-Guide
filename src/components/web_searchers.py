from abc import ABC, abstractmethod
from dataclasses import dataclass, field
import logging
from typing import Literal

import httpx


logger = logging.getLogger(__name__)


@dataclass
class SearchOptions:
    max_results: int = 5
    time_range: Literal["day", "week", "month", "year"] | None = None
    language: str | None = None  # код языка: "ru", "en"
    country: str | None = None  # код страны: "ru", "us", "de"
    include_domains: list[str] = field(default_factory=list)
    exclude_domains: list[str] = field(default_factory=list)
    topic: Literal["general", "news"] = "general"


@dataclass
class SearchResult:
    title: str
    url: str
    snippet: str
    content: str | None = None
    published_at: str | None = None


def apply_domain_operators(query: str, options: SearchOptions) -> str:
    parts = [query]
    if options.include_domains:
        sites = " OR ".join(f"site:{domain}" for domain in options.include_domains)
        parts.append(f"({sites})" if len(options.include_domains) > 1 else sites)
    parts.extend(f"-site:{domain}" for domain in options.exclude_domains)
    return " ".join(parts)


class BaseWebSearcher(ABC):
    @abstractmethod
    def search(self, query: str, options: SearchOptions | None = None) -> list[SearchResult]:
        pass


class SearXNGSearcher(BaseWebSearcher):
    def __init__(self, base_url: str, timeout: float = 15.0) -> None:
        self._client = httpx.Client(base_url=base_url, timeout=timeout)

    def _params(self, query: str, options: SearchOptions) -> dict:
        params = {
            "q": apply_domain_operators(query, options),
            "format": "json",
            "categories": "news" if options.topic == "news" else "general",
        }
        if options.time_range:
            params["time_range"] = options.time_range
        if options.language:
            params["language"] = f"{options.language}-{options.country.upper()}" if options.country else options.language
        return params

    def search(self, query: str, options: SearchOptions | None = None) -> list[SearchResult]:
        options = options or SearchOptions()
        response = self._client.get("/search", params=self._params(query, options))
        response.raise_for_status()
        items = response.json().get("results", [])[: options.max_results]
        return [
            SearchResult(
                title=item.get("title", ""),
                url=item["url"],
                snippet=item.get("content", ""),
                published_at=item.get("publishedDate"),
            )
            for item in items
        ]


class SerperSearcher(BaseWebSearcher):
    def __init__(self, api_key: str, timeout: float = 15.0) -> None:
        self._client = httpx.Client(
            base_url="https://google.serper.dev",
            headers={"X-API-KEY": api_key},
            timeout=timeout,
        )

    def _endpoint(self, options: SearchOptions) -> tuple[str, str]:
        return ("/news", "news") if options.topic == "news" else ("/search", "organic")

    def _params(self, query: str, options: SearchOptions) -> dict:
        params = {"q": apply_domain_operators(query, options), "num": options.max_results}
        if options.time_range:
            params["tbs"] = f"qdr:{options.time_range[0]}"
        if options.language:
            params["hl"] = options.language
        if options.country:
            params["gl"] = options.country
        return params

    def search(self, query: str, options: SearchOptions | None = None) -> list[SearchResult]:
        options = options or SearchOptions()
        path, results_key = self._endpoint(options)
        response = self._client.post(path, json=self._params(query, options))
        response.raise_for_status()
        items = response.json().get(results_key, [])[: options.max_results]
        return [
            SearchResult(
                title=item.get("title", ""),
                url=item["link"],
                snippet=item.get("snippet", ""),
                published_at=item.get("date"),
            )
            for item in items
        ]


class TavilySearcher(BaseWebSearcher):
    COUNTRIES = {"ru": "russia", "us": "united states", "gb": "united kingdom", "de": "germany", "fr": "france"}

    def __init__(self, api_key: str, include_raw_content: bool = True, timeout: float = 30.0) -> None:
        self._client = httpx.Client(
            base_url="https://api.tavily.com",
            headers={"Authorization": f"Bearer {api_key}"},
            timeout=timeout,
        )
        self._include_raw_content = include_raw_content

    def _params(self, query: str, options: SearchOptions) -> dict:
        params = {
            "query": query,
            "max_results": options.max_results,
            "include_raw_content": "markdown" if self._include_raw_content else False,
            "include_published_date": True,
            "topic": options.topic,
            "include_domains": options.include_domains,
            "exclude_domains": options.exclude_domains,
        }
        if options.time_range:
            params["time_range"] = options.time_range
        if options.topic == "general" and options.country in self.COUNTRIES:
            params["country"] = self.COUNTRIES[options.country]
        return params

    def search(self, query: str, options: SearchOptions | None = None) -> list[SearchResult]:
        options = options or SearchOptions()
        response = self._client.post("/search", json=self._params(query, options))
        response.raise_for_status()
        return [
            SearchResult(
                title=item.get("title", ""),
                url=item["url"],
                snippet=item.get("content", ""),
                content=item.get("raw_content"),
                published_at=item.get("published_date"),
            )
            for item in response.json().get("results", [])
        ]


class TinyFishSearcher(BaseWebSearcher):
    TIME_RANGES = {"day": 1440, "week": 10080, "month": 43200, "year": 525600}

    def __init__(self, api_key: str, timeout: float = 30.0) -> None:
        self._client = httpx.Client(
            base_url="https://api.search.tinyfish.ai",
            headers={"X-API-Key": api_key},
            timeout=timeout,
        )

    def _params(self, query: str, options: SearchOptions) -> dict:
        params = {
            "query": query,
            "domain_type": "news" if options.topic == "news" else "web",
        }
        if options.include_domains:
            params["include_domains"] = ",".join(options.include_domains)
        if options.exclude_domains:
            params["exclude_domains"] = ",".join(options.exclude_domains)
        if options.time_range:
            params["recency_minutes"] = self.TIME_RANGES[options.time_range]
        if options.language:
            params["language"] = options.language
        if options.country:
            params["location"] = options.country.upper()
        return params

    def search(self, query: str, options: SearchOptions | None = None) -> list[SearchResult]:
        options = options or SearchOptions()
        response = self._client.get("/", params=self._params(query, options))
        response.raise_for_status()
        return [
            SearchResult(
                title=item.get("title", ""),
                url=item["url"],
                snippet=item.get("snippet", ""),
                content=None,
                published_at=item.get("date"),
            )
            for item in response.json().get("results", [])[: options.max_results]
        ]


class FallbackWebSearcher(BaseWebSearcher):
    def __init__(self, searchers: list[BaseWebSearcher]) -> None:
        self._searchers = searchers

    def search(self, query: str, options: SearchOptions | None = None) -> list[SearchResult]:
        errors = []
        for searcher in self._searchers:
            try:
                results = searcher.search(query, options)
            except Exception as error:
                errors.append(f"{type(searcher).__name__}: {type(error).__name__}: {error}")
                logger.warning("Web searcher %s failed: %s", type(searcher).__name__, error)
                continue
            if results:
                return results
            errors.append(f"{type(searcher).__name__}: empty results")
        raise RuntimeError("All web searchers failed: " + "; ".join(errors))
