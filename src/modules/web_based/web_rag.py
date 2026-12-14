from src.architectures.web_rag import WebRAG
from src.components.content_extractors import TrafilaturaContentExtractor
from src.components.llm import SyncOpenAILikeLLM
from src.components.page_fetchers import HttpxPageFetcher, PlaywrightPageFetcher
from src.components.search_planners import LLMSearchPlanner
from src.components.url_guard import UrlGuard
from src.components.web_loaders import FallbackWebLoader, FireCrawlLoader, WebLoader
from src.components.web_searchers import FallbackWebSearcher, SearXNGSearcher, TavilySearcher
from src.settings import settings


llm = SyncOpenAILikeLLM(
    base_url=settings.llm.BASE_URL,
    api_key=settings.llm.API_KEY,
    model=settings.llm.MODEL,
    common_parameters={"temperature": 0},
)
url_guard = UrlGuard()
searcher = FallbackWebSearcher(
    [
        SearXNGSearcher(settings.searxng.BASE_URL),
        TavilySearcher(settings.tavily.API_KEY),
    ]
)
loader = FallbackWebLoader(
    [
        WebLoader(HttpxPageFetcher(url_guard=url_guard), TrafilaturaContentExtractor()),
        WebLoader(PlaywrightPageFetcher(url_guard=url_guard), TrafilaturaContentExtractor()),
        FireCrawlLoader(settings.firecrawl.API_KEY, url_guard=url_guard),
    ],
    url_guard=url_guard,
)
rag = WebRAG(LLMSearchPlanner(llm), searcher, loader, llm)

answer = rag.generate("Что нового в последнем релизе Python?")
print("\nОтвет:", answer.text)
print("\nИсточники:")
for i, source in enumerate(answer.sources, start=1):
    print(f"[{i}] {source.title} ({source.published_at or 'дата неизвестна'}) {source.url}")
