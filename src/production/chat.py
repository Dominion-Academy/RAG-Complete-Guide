from abc import ABC, abstractmethod
from dataclasses import dataclass
from string import Template

from src.components.llm import InputMessage, SyncOpenAILikeLLM
from src.production.pipeline import RAGAnswer, RAGPipeline
from src.production.tracing import NoOpTracer, Tracer


@dataclass(kw_only=True)
class ChatRAGAnswer(RAGAnswer):
    rewritten_query: str
    rewritten: bool = False


class BaseChatHistory(ABC):
    @abstractmethod
    def get_last_messages(self, session_id: str, top_k: int) -> list[dict[str, str]]: ...

    @abstractmethod
    def save_interaction(self, session_id: str, question: str, answer: str) -> None: ...

    @abstractmethod
    def clear(self, session_id: str) -> None: ...


class InMemoryChatHistory(BaseChatHistory):
    def __init__(self, max_messages: int = 20) -> None:
        even_limit = max_messages - (max_messages % 2)
        self._max_messages = max(2, even_limit)
        self._sessions: dict[str, list[dict[str, str]]] = {}

    def get_last_messages(self, session_id: str, top_k: int) -> list[dict[str, str]]:
        if top_k <= 0:
            return []
        messages = self._sessions.get(session_id, [])
        return [dict(message) for message in messages[-top_k:]]

    def save_interaction(self, session_id: str, question: str, answer: str) -> None:
        messages = self._sessions.setdefault(session_id, [])
        messages.extend(
            [
                {"role": "user", "content": question},
                {"role": "assistant", "content": answer},
            ]
        )
        if len(messages) > self._max_messages:
            del messages[: len(messages) - self._max_messages]

    def clear(self, session_id: str) -> None:
        self._sessions.pop(session_id, None)


class FollowUpRewriter:
    REWRITE_PROMPT = Template(
        "Ты переписываешь последний вопрос пользователя в самостоятельный поисковый запрос "
        "для диалога технической поддержки AI HelpDesk.\n"
        "История диалога:\n$history\n\n"
        "Последний вопрос: $question\n\n"
        "Замени местоимения и неполные ссылки на сущности из истории. "
        "Если вопрос уже самостоятельный, верни его без изменений. "
        "Сохрани язык вопроса. Верни ТОЛЬКО сам текст вопроса пояснений и markdown"
    )

    def __init__(self, llm: SyncOpenAILikeLLM, tracer: Tracer | None = None) -> None:
        self._llm = llm
        self._tracer = tracer or NoOpTracer()

    def rewrite(self, history: list[dict[str, str]], question: str) -> str:
        if not history:
            return question
        history_text = "\n".join(f"{message['role']}: {message['content']}" for message in history)
        prompt = self.REWRITE_PROMPT.substitute({"history": history_text, "question": question})
        with self._tracer.span(
            "chat.rewrite_query",
            span_type="CHAIN",
            attributes={"history_length": len(history)},
        ) as span:
            answer = self._llm.generate_answer([InputMessage(role="user", content=prompt)])
            standalone_query = answer.content
            span.set_outputs({"standalone_query": standalone_query, "input_tokens": answer.input_tokens, "output_tokens": answer.output_tokens})
        return standalone_query or question


class ChatRAG:
    def __init__(
        self,
        inner: RAGPipeline,
        history: BaseChatHistory,
        rewriter: FollowUpRewriter,
        max_history_messages: int = 10,
        tracer: Tracer | None = None,
    ) -> None:
        self._inner = inner
        self._history = history
        self._rewriter = rewriter
        self._max_history_messages = max_history_messages
        self._tracer = tracer or NoOpTracer()

    def ask(self, session_id: str, question: str) -> ChatRAGAnswer:
        history = self._history.get_last_messages(session_id, self._max_history_messages)
        rewritten_query = self._rewriter.rewrite(history, question)
        answer: RAGAnswer = self._inner.generate(rewritten_query)
        if not answer.degraded:
            self._history.save_interaction(session_id, question, answer.text)
        return ChatRAGAnswer(
            **answer.__dict__,
            rewritten_query=rewritten_query,
            rewritten=rewritten_query != question,
        )
