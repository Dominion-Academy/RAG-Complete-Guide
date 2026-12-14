from src.components.llm import SyncOpenAILikeLLM
from src.components.search_planners import LLMSearchPlanner
from src.components.web_searchers import SerperSearcher
from src.settings import settings


llm = SyncOpenAILikeLLM(
    base_url=settings.llm.BASE_URL,
    api_key=settings.llm.API_KEY,
    model=settings.llm.MODEL,
    common_parameters={"temperature": 0},
)
planner = LLMSearchPlanner(llm)
searcher = SerperSearcher(settings.serper.API_KEY)

plan = planner.plan("Как работает GIL?")
print(plan)
for query in plan.queries:
    print(f"\n=== {query}")
    for result in searcher.search(query, plan.options):
        print(result.published_at, result.url)
