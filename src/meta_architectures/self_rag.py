from dataclasses import dataclass
import json
from string import Template

from src.components.knowledge_storage import Document, SimpleRetriever
from src.components.llm import InputMessage, SyncOpenAILikeLLM
from src.components.utils import repair_json_string


@dataclass
class Critique:
    relevant: bool
    supported: bool
    useful: bool


@dataclass
class SelfRAGAnswer:
    text: str
    need_retrieval: bool
    relevant: bool | None
    supported: bool | None
    useful: bool | None
    attempts: int


class SelfRAG:
    RETRIEVE_PROMPT = Template(
        "Decide whether the assistant needs to search the AI HelpDesk knowledge base to answer the question.\n"
        "Question: $query\n\n"
        "Return ONLY a JSON object with the fields:\n"
        '- "retrieve": true if facts from the knowledge base are needed, otherwise false;\n'
        '- "reason": a short explanation in the language of the question.'
    )
    CRITIQUE_PROMPT = Template(
        "You critique an answer produced by a RAG assistant.\n"
        "Question: $query\n\nAnswer:\n$answer\n\nDocuments:\n$documents\n\n"
        "Evaluate three statements:\n"
        "- relevant: the documents are relevant to the question;\n"
        "- supported: the answer is supported by the documents;\n"
        "- useful: the answer is useful and understandable.\n"
        "Return ONLY a JSON object with boolean fields "
        '"relevant", "supported" and "useful".'
    )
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
        llm: SyncOpenAILikeLLM,
        retriever: SimpleRetriever,
        top_k: int = 5,
        max_chars: int = 8000,
        max_attempts: int = 2,
    ) -> None:
        self._llm = llm
        self._retriever = retriever
        self._top_k = top_k
        self._max_chars = max_chars
        self._max_attempts = max_attempts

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

    def decide_retrieval(self, query: str) -> bool:
        prompt = self.RETRIEVE_PROMPT.substitute({"query": query})
        raw = self._llm.generate_answer([InputMessage(role="user", content=prompt)]).content
        try:
            data = json.loads(repair_json_string(raw))
        except json.JSONDecodeError:
            data = None
        if isinstance(data, dict) and isinstance(data.get("retrieve"), bool):
            return data["retrieve"]
        return True

    def critique(self, query: str, answer: str, documents: list[Document]) -> Critique:
        prompt = self.CRITIQUE_PROMPT.substitute({"query": query, "answer": answer, "documents": self._build_context(documents)})
        raw = self._llm.generate_answer([InputMessage(role="user", content=prompt)]).content
        try:
            data = json.loads(repair_json_string(raw))
        except json.JSONDecodeError:
            data = None
        keys = ("relevant", "supported", "useful")
        if isinstance(data, dict) and all(isinstance(data.get(key), bool) for key in keys):
            return Critique(relevant=data["relevant"], supported=data["supported"], useful=data["useful"])
        return Critique(relevant=True, supported=False, useful=False)

    def generate(self, query: str) -> SelfRAGAnswer:
        need_retrieval = self.decide_retrieval(query)
        if not need_retrieval:
            messages = [
                InputMessage(role="system", content=self.DIRECT_SYSTEM_PROMPT.substitute()),
                InputMessage(role="user", content=self.DIRECT_USER_PROMPT.substitute({"query": query})),
            ]
            answer = self._llm.generate_answer(messages)
            return SelfRAGAnswer(
                text=answer.content,
                need_retrieval=False,
                relevant=None,
                supported=None,
                useful=None,
                attempts=1,
            )

        documents = self._retriever.retrieve(query, self._top_k)
        context = self._build_context(documents)
        last_text = ""
        last_critique = Critique(relevant=True, supported=False, useful=False)
        feedback = ""
        attempts = 0
        while attempts < self._max_attempts:
            attempts += 1
            user_prompt = self.USER_PROMPT.substitute({"query": query, "context": context})
            if feedback:
                user_prompt = f"{user_prompt}\n\nCritique of the previous answer:\n{feedback}"
            messages = [
                InputMessage(role="system", content=self.SYSTEM_PROMPT.substitute()),
                InputMessage(role="user", content=user_prompt),
            ]
            answer = self._llm.generate_answer(messages)
            last_text = answer.content
            last_critique = self.critique(query, last_text, documents)
            if last_critique.relevant and last_critique.supported:
                break
            feedback = (
                f"relevant={last_critique.relevant}, supported={last_critique.supported}, useful={last_critique.useful}. "
                "Use the documents more carefully and regenerate the answer."
            )

        return SelfRAGAnswer(
            text=last_text,
            need_retrieval=True,
            relevant=last_critique.relevant,
            supported=last_critique.supported,
            useful=last_critique.useful,
            attempts=attempts,
        )
