from dataclasses import dataclass
import json
from string import Template

from src.components.knowledge_storage import Document, SimpleRetriever
from src.components.llm import InputMessage, SyncOpenAILikeLLM
from src.components.utils import deduplicate_documents, repair_json_string


@dataclass
class CorrectiveAnswer:
    text: str
    label: str
    query_used: str
    documents: list[Document]


class CorrectiveRAG:
    LABELS = ("correct", "incorrect", "ambiguous")
    EVAL_PROMPT = Template(
        "You evaluate whether retrieved documents are relevant and sufficient to answer the question.\n"
        "Question: $query\n\nDocuments:\n$documents\n\n"
        "Choose exactly one label:\n"
        '- "correct": the documents contain the answer;\n'
        '- "incorrect": the documents are irrelevant or do not contain the answer;\n'
        '- "ambiguous": the documents partially help or contain mixed information.\n'
        "Return ONLY a JSON object with the fields:\n"
        '- "label": "correct", "incorrect" or "ambiguous";\n'
        '- "reason": a short explanation in the language of the question.'
    )
    REWRITE_PROMPT = Template(
        "Rewrite the question into a short search query for the same knowledge base. "
        "Keep the key entities and facts. Return only the query text.\n"
        "Question: $query"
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
        top_k: int = 5,
        max_chars: int = 8000,
    ) -> None:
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

    def evaluate(self, query: str, documents: list[Document]) -> str:
        prompt = self.EVAL_PROMPT.substitute({"query": query, "documents": self._build_context(documents)})
        raw = self._llm.generate_answer([InputMessage(role="user", content=prompt)]).content
        try:
            data = json.loads(repair_json_string(raw))
        except json.JSONDecodeError:
            data = None
        if isinstance(data, dict) and data.get("label") in self.LABELS:
            return data["label"]
        return "ambiguous"

    def rewrite_query(self, query: str) -> str:
        prompt = self.REWRITE_PROMPT.substitute({"query": query})
        rewritten = self._llm.generate_answer([InputMessage(role="user", content=prompt)]).content.strip()
        return rewritten or query

    def generate(self, query: str) -> CorrectiveAnswer:
        documents = self._retriever.retrieve(query, self._top_k)
        label = self.evaluate(query, documents)
        query_used = query
        if label == "incorrect":
            query_used = self.rewrite_query(query)
            documents = self._retriever.retrieve(query_used, self._top_k)
        elif label == "ambiguous":
            query_used = self.rewrite_query(query)
            extra_documents = self._retriever.retrieve(query_used, self._top_k)
            documents = deduplicate_documents(documents, extra_documents)

        messages = [
            InputMessage(role="system", content=self.SYSTEM_PROMPT.substitute()),
            InputMessage(
                role="user", content=self.USER_PROMPT.substitute({"query": query, "context": self._build_context(documents)})
            ),
        ]
        answer = self._llm.generate_answer(messages)
        return CorrectiveAnswer(text=answer.content, label=label, query_used=query_used, documents=documents)
