from string import Template

from src.components.knowledge_storage import Document
from src.components.llm import AIAnswer, InputMessage, SyncOpenAILikeLLM
from src.components.rerankers import BaseReranker
from src.components.utils import format_documents


class AllDataInContextRAG:
    SYSTEM_PROMPT = Template(
        "You are a useful assistant. Answer the user's question briefly using only the contextual data. "
        "Use the language of the question for your entire response."
    )
    USER_PROMPT = Template("Question: $query\n\nContext (the ONLY source of truth):\n$context")

    def __init__(self, llm: SyncOpenAILikeLLM) -> None:
        self._llm = llm

    def generate(self, query: str, documents: list[Document]) -> AIAnswer:
        system_prompt = self.SYSTEM_PROMPT.substitute()
        user_prompt = self.USER_PROMPT.substitute({"query": query, "context": format_documents(documents)})
        messages = [InputMessage(role="system", content=system_prompt), InputMessage(role="user", content=user_prompt)]
        return self._llm.generate_answer(messages)


class CompressedContextRAG:
    SYSTEM_PROMPT = Template(
        "You are a useful assistant. Answer the user's question briefly using only the contextual data. "
        "Use the language of the question for your entire response."
    )
    USER_PROMPT = Template("Question: $query\n\nContext (the ONLY source of truth):\n$context")

    def __init__(self, llm: SyncOpenAILikeLLM, reranker: BaseReranker, max_chars: int = 8000) -> None:
        self._llm = llm
        self._reranker = reranker
        self._max_chars = max_chars

    def select(self, query: str, documents: list[Document]) -> list[Document]:
        if not documents:
            return []
        ranked = self._reranker.rerank(query, documents, top_k=len(documents))
        selected = []
        remaining = self._max_chars
        for document in ranked:
            if remaining <= 0:
                break
            text = document.text[:remaining]
            if not text:
                break
            selected.append(Document(id=document.id, text=text, metadata=document.metadata))
            remaining -= len(text)
        return selected

    def generate(self, query: str, documents: list[Document]) -> AIAnswer:
        selected = self.select(query, documents)
        system_prompt = self.SYSTEM_PROMPT.substitute()
        user_prompt = self.USER_PROMPT.substitute({"query": query, "context": format_documents(selected)})
        messages = [InputMessage(role="system", content=system_prompt), InputMessage(role="user", content=user_prompt)]
        return self._llm.generate_answer(messages)
