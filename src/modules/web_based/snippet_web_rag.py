from src.architectures.web_rag import SnippetWebRAG
from src.components.llm import SyncOpenAILikeLLM
from src.components.web_searchers import SearchOptions, SearXNGSearcher
from src.settings import settings


searcher = SearXNGSearcher(settings.searxng.BASE_URL)
llm = SyncOpenAILikeLLM(
    base_url=settings.llm.BASE_URL,
    api_key=settings.llm.API_KEY,
    model=settings.llm.MODEL,
    common_parameters={"temperature": 0},
)
rag = SnippetWebRAG(searcher, llm, SearchOptions(max_results=5))
answer = rag.generate("Что нового в последнем релизе Python?")
print("\nОтвет: ", answer.content)
