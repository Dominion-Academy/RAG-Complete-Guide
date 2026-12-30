from dataclasses import dataclass
import json
from string import Template
from typing import TYPE_CHECKING

from src.components.knowledge_storage import Document, SimpleRetriever
from src.components.llm import InputMessage, SyncOpenAILikeLLM
from src.components.utils import repair_json_string


if TYPE_CHECKING:
    from uuid import UUID


@dataclass
class IterationStep:
    query: str
    documents: list[Document]
    sufficient: bool | None = None


@dataclass
class IterativeAnswer:
    text: str
    steps: list[IterationStep]


class IterativeRAG:
    SUFFICIENCY_PROMPT = Template(
        "You check whether the collected context is enough to answer the question.\n"
        "Question: $query\n\nContext:\n$context\n\n"
        "Return ONLY a JSON object with the fields:\n"
        '- "sufficient": true if the context contains all facts needed for the answer, otherwise false;\n'
        '- "next_query": a short search query for the missing facts, or null if the context is sufficient.'
    )
    SYSTEM_PROMPT = Template(
        "You are a useful assistant. Answer the user's question briefly using only the contextual data. "
        "Use the language of the question for your entire response."
    )
    USER_PROMPT = Template("Question: $query\n\nContext (the ONLY source of truth):\n$context")

    def __init__(
        self,
        llm: SyncOpenAILikeLLM,
        retriever: SimpleRetriever,
        max_iterations: int = 3,
        top_k: int = 5,
        max_chars: int = 8000,
    ) -> None:
        self._llm = llm
        self._retriever = retriever
        self._max_iterations = max_iterations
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

    def _check_sufficiency(self, query: str, documents: list[Document]) -> tuple[bool, str | None]:
        prompt = self.SUFFICIENCY_PROMPT.substitute({"query": query, "context": self._build_context(documents)})
        raw = self._llm.generate_answer([InputMessage(role="user", content=prompt)]).content
        try:
            data = json.loads(repair_json_string(raw))
        except json.JSONDecodeError:
            return True, None
        if not isinstance(data, dict) or not isinstance(data.get("sufficient"), bool):
            return True, None
        raw_next = data.get("next_query")
        next_query = raw_next.strip() if isinstance(raw_next, str) and raw_next.strip() else None
        return data["sufficient"], next_query

    def generate(self, query: str) -> IterativeAnswer:
        steps: list[IterationStep] = []
        accumulated: dict[UUID, Document] = {}
        seen_queries: set[str] = set()
        current_query = query

        for iteration in range(self._max_iterations):
            if current_query in seen_queries:
                break
            seen_queries.add(current_query)
            documents = self._retriever.retrieve(current_query, self._top_k)
            new_documents = [document for document in documents if document.id not in accumulated]
            steps.append(IterationStep(query=current_query, documents=documents))
            accumulated.update({document.id: document for document in new_documents})

            if iteration == self._max_iterations - 1 or not new_documents:
                break
            sufficient, next_query = self._check_sufficiency(query, list(accumulated.values()))
            steps[-1].sufficient = sufficient
            if sufficient or not next_query or next_query in seen_queries:
                break
            current_query = next_query

        messages = [
            InputMessage(role="system", content=self.SYSTEM_PROMPT.substitute()),
            InputMessage(
                role="user",
                content=self.USER_PROMPT.substitute({"query": query, "context": self._build_context(list(accumulated.values()))}),
            ),
        ]
        answer = self._llm.generate_answer(messages)
        return IterativeAnswer(text=answer.content, steps=steps)
