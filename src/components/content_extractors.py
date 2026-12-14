from abc import ABC, abstractmethod
from dataclasses import dataclass

from bs4 import BeautifulSoup
import trafilatura

from src.components.page_fetchers import FetchedPage


@dataclass
class WebDocument:
    url: str
    title: str
    text: str
    published_at: str | None = None


class BaseContentExtractor(ABC):
    @abstractmethod
    def extract(self, page: FetchedPage) -> WebDocument | None:
        pass


class BS4ContentExtractor(BaseContentExtractor):
    NOISE_TAGS = ["script", "style", "noscript", "nav", "header", "footer", "aside", "form", "iframe", "svg"]

    def extract(self, page: FetchedPage) -> WebDocument | None:
        soup = BeautifulSoup(page.html, "html.parser")
        for tag in soup(self.NOISE_TAGS):
            tag.decompose()
        root = soup.find("article") or soup.find("main") or soup.body
        if root is None:
            return None
        lines = (line.strip() for line in root.get_text("\n").splitlines())
        text = "\n".join(line for line in lines if line)
        title = soup.title.get_text(strip=True) if soup.title else ""
        return WebDocument(url=page.url, title=title, text=text)


class TrafilaturaContentExtractor(BaseContentExtractor):
    def __init__(self, favor_precision: bool = True, include_tables: bool = True) -> None:
        self._favor_precision = favor_precision
        self._include_tables = include_tables

    def extract(self, page: FetchedPage) -> WebDocument | None:
        text = trafilatura.extract(
            page.html,
            url=page.final_url,
            output_format="markdown",
            include_tables=self._include_tables,
            include_comments=False,
            favor_precision=self._favor_precision,
        )
        if not text:
            return None
        metadata = trafilatura.extract_metadata(page.html, default_url=page.final_url)
        return WebDocument(
            url=page.url,
            title=(metadata.title if metadata else None) or "",
            text=text,
            published_at=metadata.date if metadata else None,
        )
