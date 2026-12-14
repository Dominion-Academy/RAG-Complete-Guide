from dataclasses import dataclass
from datetime import date
import json
from string import Template

from src.components.llm import InputMessage, SyncOpenAILikeLLM
from src.components.utils import repair_json_string
from src.components.web_searchers import SearchOptions


@dataclass
class SearchPlan:
    queries: list[str]
    options: SearchOptions


class LLMSearchPlanner:
    PROMPT = Template(
        "You plan web searches for a question-answering system. Today is $today.\n"
        "Question: $query\n\n"
        "Return ONLY a JSON object with the fields:\n"
        '- "queries": 1-$max_queries short keyword search queries in the language of the best sources '
        "(official documentation and primary sources are usually in English);\n"
        '- "time_range": "day", "week", "month", "year" or null. '
        "Use it only for questions about recent events, and choose a period wide enough not to lose the answer;\n"
        '- "topic": "news" for questions about events, otherwise "general";\n'
        '- "include_domains": domains of authoritative sources if they are obvious, otherwise [].\n'
        "Replace relative dates (yesterday, this year) with exact dates. "
        "Do not include personal data from the question in the queries."
    )
    TIME_RANGES = ("day", "week", "month", "year")

    def __init__(self, llm: SyncOpenAILikeLLM, max_queries: int = 3, max_results: int = 5) -> None:
        self._llm = llm
        self._max_queries = max_queries
        self._max_results = max_results

    def plan(self, query: str) -> SearchPlan:
        prompt = self.PROMPT.substitute({"today": date.today().isoformat(), "query": query, "max_queries": self._max_queries})
        raw = self._llm.generate_answer([InputMessage(role="user", content=prompt)]).content
        try:
            data = json.loads(repair_json_string(raw))
        except json.JSONDecodeError:
            data = None
        if not isinstance(data, dict):
            return SearchPlan(queries=[query], options=SearchOptions(max_results=self._max_results))
        raw_queries = data.get("queries", [])
        queries = [q.strip() for q in raw_queries if isinstance(q, str) and q.strip()] if isinstance(raw_queries, list) else []
        time_range = data.get("time_range")
        raw_domains = data.get("include_domains", [])
        include_domains = [domain for domain in raw_domains if isinstance(domain, str)] if isinstance(raw_domains, list) else []
        options = SearchOptions(
            max_results=self._max_results,
            time_range=time_range if time_range in self.TIME_RANGES else None,
            topic="news" if data.get("topic") == "news" else "general",
            include_domains=include_domains,
        )
        return SearchPlan(queries=queries[: self._max_queries] or [query], options=options)
