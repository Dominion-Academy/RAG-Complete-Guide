from dataclasses import dataclass
from datetime import date
from string import Template

from src.components.llm import InputMessage, SyncOpenAILikeLLM
from src.components.web_searchers import BaseWebSearcher, SearchOptions, SearchResult, SearXNGSearcher
from src.settings import settings


QUESTION = "Что нового в последнем стабильном релизе Python и когда он вышел?"


@dataclass
class RadarAnswer:
    text: str
    sources: list[SearchResult]


class SimpleReleaseRadar:
    SYSTEM_PROMPT = Template(
        "You are a release tracking assistant. Today is $today. "
        "Answer the question in the language of the question using only the search results. "
        "Cite the sources by their numbers in square brackets, e.g. [1]. "
        "If the search results do not contain the answer, say so."
    )
    USER_PROMPT = Template("Question: $query\n\nSearch results:\n$context")

    def __init__(
        self,
        searcher: BaseWebSearcher,
        llm: SyncOpenAILikeLLM,
        options: SearchOptions | None = None,
    ) -> None:
        self._searcher = searcher
        self._llm = llm
        self._options = options or SearchOptions()

    def retrieve(self, query: str) -> list[SearchResult]:
        return self._searcher.search(query, self._options)

    @staticmethod
    def _format_context(results: list[SearchResult]) -> str:
        return "\n\n".join(
            f"[{i}] {result.title}\nURL: {result.url}\n{result.snippet}"
            for i, result in enumerate(results, start=1)
        )

    def generate(self, query: str) -> RadarAnswer:
        results = self.retrieve(query)
        system_prompt = self.SYSTEM_PROMPT.substitute({"today": date.today().isoformat()})
        user_prompt = self.USER_PROMPT.substitute({"query": query, "context": self._format_context(results)})
        messages = [InputMessage(role="system", content=system_prompt), InputMessage(role="user", content=user_prompt)]
        answer = self._llm.generate_answer(messages)
        return RadarAnswer(text=answer.content, sources=results)


def main() -> None:
    llm = SyncOpenAILikeLLM(
        base_url=settings.llm.BASE_URL,
        api_key=settings.llm.API_KEY,
        model=settings.llm.MODEL,
        common_parameters={"temperature": 0},
    )
    radar = SimpleReleaseRadar(SearXNGSearcher(settings.searxng.BASE_URL), llm)
    answer = radar.generate(QUESTION)
    print("\nОтвет:", answer.text)
    print("\nИсточники:")
    for i, source in enumerate(answer.sources, start=1):
        print(f"[{i}] {source.title} ({source.published_at or 'дата неизвестна'}) {source.url}")


if __name__ == "__main__":
    main()
