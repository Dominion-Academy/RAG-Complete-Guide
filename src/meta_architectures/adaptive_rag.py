from dataclasses import dataclass
import json
from string import Template

from src.components.knowledge_storage import Document, SimpleRetriever
from src.components.llm import InputMessage, SyncOpenAILikeLLM
from src.components.utils import repair_json_string


@dataclass
class RouteDecision:
    route: str
    reason: str


@dataclass
class AdaptiveAnswer:
    text: str
    route: str
    documents: list[Document]
    reason: str = ""


class QueryRouter:
    ROUTES = ("no_retrieval", "vector_search")
    ROUTER_PROMPT = Template(
        "You route questions for a RAG assistant that has a knowledge base about AI HelpDesk. "
        "Choose exactly one route:\n"
        '- "no_retrieval": greetings, small talk, or general questions that do not need the knowledge base;\n'
        '- "vector_search": questions about AI HelpDesk, its rules, employees, clients, or documents.\n'
        "Question: $query\n\n"
        "Return ONLY a JSON object with the fields:\n"
        '- "route": "no_retrieval" or "vector_search";\n'
        '- "reason": a short explanation in the language of the question.'
    )

    def __init__(self, llm: SyncOpenAILikeLLM) -> None:
        self._llm = llm

    def route(self, query: str) -> RouteDecision:
        prompt = self.ROUTER_PROMPT.substitute({"query": query})
        raw = self._llm.generate_answer([InputMessage(role="user", content=prompt)]).content
        try:
            data = json.loads(repair_json_string(raw))
        except json.JSONDecodeError:
            data = None
        if isinstance(data, dict) and data.get("route") in self.ROUTES:
            reason = data.get("reason") if isinstance(data.get("reason"), str) else ""
            return RouteDecision(route=data["route"], reason=reason)
        return RouteDecision(route="vector_search", reason="Запасной маршрут: не удалось разобрать ответ модели.")


class AdaptiveRAG:
    DIRECT_SYSTEM_PROMPT = Template(
        "You are a useful assistant. Answer the user's question briefly. Use the language of the question."
    )
    DIRECT_USER_PROMPT = Template("Question: $query")
    SYSTEM_PROMPT = Template(
        "You are a useful assistant. Answer the user's question briefly using only the contextual data. "
        "Use the language of the question for your entire response."
    )
    USER_PROMPT = Template("Question: $query\n\nContext (the ONLY source of truth):\n$context")

    def __init__(
        self,
        router: QueryRouter,
        llm: SyncOpenAILikeLLM,
        retriever: SimpleRetriever,
        top_k: int = 5,
        max_chars: int = 8000,
    ) -> None:
        self._router = router
        self._llm = llm
        self._retriever = retriever
        self._top_k = top_k
        self._max_chars = max_chars

    def _build_context(self, documents: list[Document]) -> str:
        parts = []
        remaining = self._max_chars
        for index, document in enumerate(documents, start=1):
            if remaining <= 0:
                break
            title = document.metadata.get("title") or document.metadata.get("source") or f"Документ {index}"
            text = document.text[:remaining]
            if not text:
                break
            parts.append(f"[{index}] {title}\n{text}")
            remaining -= len(text)
        return "\n\n".join(parts)

    def generate(self, query: str) -> AdaptiveAnswer:
        decision = self._router.route(query)
        route = decision.route if decision.route in QueryRouter.ROUTES else "vector_search"
        if route == "no_retrieval":
            messages = [
                InputMessage(role="system", content=self.DIRECT_SYSTEM_PROMPT.substitute()),
                InputMessage(role="user", content=self.DIRECT_USER_PROMPT.substitute({"query": query})),
            ]
            answer = self._llm.generate_answer(messages)
            return AdaptiveAnswer(text=answer.content, route=route, documents=[], reason=decision.reason)

        documents = self._retriever.retrieve(query, self._top_k)
        messages = [
            InputMessage(role="system", content=self.SYSTEM_PROMPT.substitute()),
            InputMessage(
                role="user", content=self.USER_PROMPT.substitute({"query": query, "context": self._build_context(documents)})
            ),
        ]
        answer = self._llm.generate_answer(messages)
        return AdaptiveAnswer(text=answer.content, route=route, documents=documents, reason=decision.reason)
