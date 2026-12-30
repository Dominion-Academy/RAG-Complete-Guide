from src.components.llm import SyncOpenAILikeLLM
from src.settings import settings


def create_llm() -> SyncOpenAILikeLLM:
    return SyncOpenAILikeLLM(
        base_url=settings.llm.BASE_URL,
        api_key=settings.llm.API_KEY,
        model=settings.llm.MODEL,
        common_parameters={"temperature": 0},
    )
