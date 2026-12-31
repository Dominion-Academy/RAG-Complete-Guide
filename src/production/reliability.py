from collections.abc import Callable
from dataclasses import dataclass
import inspect
import random
import time
from typing import Any

from src.components.knowledge_storage import Document
from src.components.llm import AIAnswer, InputMessage
from src.production.pipeline import RAGAnswer, build_generation_messages
from src.production.tracing import NoOpTracer, Tracer


DEGRADED_RETRIEVAL_MESSAGE = "Не удалось получить контекст из базы знаний. Попробуйте позже."
DEGRADED_LLM_MESSAGE = "Не удалось получить ответ от модели. Попробуйте позже."


@dataclass
class RetryPolicy:
    max_attempts: int = 3
    base_delay: float = 0.5
    max_delay: float = 4.0
    jitter: float = 0.25


class DependencyUnavailableError(Exception):
    pass


def is_retryable(error: BaseException) -> bool:
    if isinstance(error, (TimeoutError, ConnectionError)):
        return True
    status_code = getattr(error, "status_code", None)
    if isinstance(status_code, int):
        return status_code in {408, 409, 425, 429} or status_code >= 500
    return False


def retry_call(
    func: Callable[[], Any],
    policy: RetryPolicy,
    sleeper: Callable[[float], None] = time.sleep,
    on_retry: Callable[[int, BaseException, float], None] | None = None,
) -> Any:
    attempt = 0
    while True:
        attempt += 1
        try:
            return func()
        except Exception as error:
            if not is_retryable(error):
                raise
            if attempt >= policy.max_attempts:
                raise DependencyUnavailableError(
                    f"Вызов не удался после {attempt} попыток: {type(error).__name__}: {error}"
                ) from error
            delay = min(policy.max_delay, policy.base_delay * (2 ** (attempt - 1)))
            if policy.jitter > 0:
                delay += random.uniform(0.0, policy.jitter * delay)
            if on_retry is not None:
                on_retry(attempt + 1, error, delay)
            sleeper(delay)


@dataclass
class LLMOutcome:
    answer: AIAnswer
    degraded: bool
    attempts: int
    error: str | None = None


@dataclass
class RetrievalOutcome:
    documents: list[Document]
    degraded: bool
    attempts: int
    error: str | None = None
    available: bool = True


class TemplateFallbackLLM:
    def __init__(self, message: str = "Сервис временно недоступен. Попробуйте повторить запрос позже.") -> None:
        self._message = message

    def generate_answer(self, messages: list[InputMessage], **kwargs: Any) -> AIAnswer:
        _ = (messages, kwargs)
        return AIAnswer(content=self._message, input_tokens=0, output_tokens=0)


class ResilientLLM:
    def __init__(
        self,
        primary: Any,
        fallback: Any | None = None,
        policy: RetryPolicy | None = None,
        sleeper: Callable[[float], None] = time.sleep,
    ) -> None:
        self._primary = primary
        self._fallback = fallback
        self._policy = policy or RetryPolicy()
        self._sleeper = sleeper

    def generate(self, messages: list[InputMessage], **kwargs: Any) -> LLMOutcome:
        attempts = 0

        def call_primary() -> AIAnswer:
            nonlocal attempts
            attempts += 1
            return self._primary.generate_answer(messages, **kwargs)

        try:
            answer = retry_call(call_primary, self._policy, sleeper=self._sleeper)
        except Exception as error:
            error_text = f"{type(error).__name__}: {error}"
            if self._fallback is None:
                if isinstance(error, DependencyUnavailableError):
                    error.attempts = attempts  # type: ignore[attr-defined]
                    raise
                wrapped = DependencyUnavailableError(error_text)
                wrapped.attempts = attempts  # type: ignore[attr-defined]
                raise wrapped from error
            try:
                fallback_answer = self._fallback.generate_answer(messages, **kwargs)
            except Exception as fallback_error:
                raise DependencyUnavailableError(
                    f"Fallback тоже недоступен: {type(fallback_error).__name__}: {fallback_error}"
                ) from fallback_error
            return LLMOutcome(answer=fallback_answer, degraded=True, attempts=attempts, error=error_text)

        return LLMOutcome(answer=answer, degraded=False, attempts=attempts)

    def generate_answer(self, messages: list[InputMessage], **kwargs: Any) -> AIAnswer:
        return self.generate(messages, **kwargs).answer


def _call_retrieve(retriever: Any, query: str, top_k: int, query_filter: Any = None) -> list[Document]:
    if query_filter is not None:
        parameters = inspect.signature(retriever.retrieve).parameters
        supports_filter = "query_filter" in parameters or any(
            parameter.kind == inspect.Parameter.VAR_KEYWORD for parameter in parameters.values()
        )
        if not supports_filter:
            raise TypeError("Retriever не поддерживает query_filter")
        return retriever.retrieve(query, top_k, query_filter=query_filter)
    return retriever.retrieve(query, top_k)


class ResilientRetriever:
    def __init__(
        self,
        base_retriever: Any,
        fallback: Any | None = None,
        policy: RetryPolicy | None = None,
        sleeper: Callable[[float], None] = time.sleep,
    ) -> None:
        self._base_retriever = base_retriever
        self._fallback = fallback
        self._policy = policy or RetryPolicy()
        self._sleeper = sleeper

    def retrieve_with_status(
        self,
        query: str,
        top_k: int,
        query_filter: Any = None,
    ) -> RetrievalOutcome:
        attempts = 0

        def call_base() -> list[Document]:
            nonlocal attempts
            attempts += 1
            return _call_retrieve(self._base_retriever, query, top_k, query_filter)

        try:
            documents = retry_call(call_base, self._policy, sleeper=self._sleeper)
        except Exception as error:
            error_text = f"{type(error).__name__}: {error}"
            if self._fallback is not None:
                try:
                    fallback_documents = _call_retrieve(self._fallback, query, top_k, query_filter)
                except Exception as fallback_error:
                    return RetrievalOutcome(
                        documents=[],
                        degraded=True,
                        attempts=attempts,
                        error=f"{error_text}; fallback: {type(fallback_error).__name__}: {fallback_error}",
                        available=False,
                    )
                return RetrievalOutcome(
                    documents=fallback_documents,
                    degraded=True,
                    attempts=attempts,
                    error=error_text,
                    available=True,
                )
            return RetrievalOutcome(
                documents=[],
                degraded=True,
                attempts=attempts,
                error=error_text,
                available=False,
            )

        return RetrievalOutcome(documents=documents, degraded=False, attempts=attempts)

    def retrieve(self, query: str, top_k: int, query_filter: Any = None) -> list[Document]:
        return self.retrieve_with_status(query, top_k, query_filter=query_filter).documents


class ResilientRAG:
    def __init__(
        self,
        llm: ResilientLLM,
        retriever: ResilientRetriever,
        top_k: int = 5,
        max_chars: int = 8000,
        tracer: Tracer | None = None,
    ) -> None:
        self._llm = llm
        self._retriever = retriever
        self._top_k = top_k
        self._max_chars = max_chars
        self._tracer = tracer or NoOpTracer()

    def generate(self, query: str) -> RAGAnswer:
        with self._tracer.span("resilient.retrieval", span_type="RETRIEVER", attributes={"top_k": self._top_k}) as span:
            retrieval_started = time.perf_counter()
            outcome = self._retriever.retrieve_with_status(query, self._top_k)
            retrieval_ms = (time.perf_counter() - retrieval_started) * 1000
            span.set_attribute("degraded", outcome.degraded)
            span.set_attribute("attempts", outcome.attempts)
            span.set_attribute("available", outcome.available)
            span.set_attribute("documents_count", len(outcome.documents))

        timings_ms = {"retrieval": retrieval_ms}
        if not outcome.available:
            return RAGAnswer(
                text=DEGRADED_RETRIEVAL_MESSAGE,
                documents=[],
                degraded=True,
                metadata={
                    "stage": "retrieval",
                    "attempts_retrieval": outcome.attempts,
                    "error_retrieval": outcome.error,
                    "attempts_llm": 0,
                    "error_llm": None,
                },
                timings_ms=timings_ms,
            )

        messages = build_generation_messages(query, outcome.documents, self._max_chars)
        with self._tracer.span("resilient.generation", span_type="LLM") as span:
            generation_started = time.perf_counter()
            try:
                llm_outcome = self._llm.generate(messages)
            except DependencyUnavailableError as error:
                generation_ms = (time.perf_counter() - generation_started) * 1000
                timings_ms["generation"] = generation_ms
                span.set_attribute("degraded", True)
                span.set_attribute("error", type(error).__name__)
                return RAGAnswer(
                    text=DEGRADED_LLM_MESSAGE,
                    documents=outcome.documents,
                    degraded=True,
                    metadata={
                        "stage": "generation",
                        "attempts_retrieval": outcome.attempts,
                        "error_retrieval": outcome.error,
                        "attempts_llm": getattr(error, "attempts", 0),
                        "error_llm": f"{type(error).__name__}: {error}",
                    },
                    timings_ms=timings_ms,
                )
            generation_ms = (time.perf_counter() - generation_started) * 1000
            timings_ms["generation"] = generation_ms
            span.set_attribute("degraded", llm_outcome.degraded)
            span.set_attribute("attempts", llm_outcome.attempts)
            span.set_attribute("input_tokens", llm_outcome.answer.input_tokens)
            span.set_attribute("output_tokens", llm_outcome.answer.output_tokens)

        degraded = outcome.degraded or llm_outcome.degraded
        return RAGAnswer(
            text=llm_outcome.answer.content,
            documents=outcome.documents,
            input_tokens=llm_outcome.answer.input_tokens,
            output_tokens=llm_outcome.answer.output_tokens,
            degraded=degraded,
            metadata={
                "stage": "degraded" if degraded else "ok",
                "attempts_retrieval": outcome.attempts,
                "error_retrieval": outcome.error,
                "attempts_llm": llm_outcome.attempts,
                "error_llm": llm_outcome.error,
            },
            timings_ms=timings_ms,
        )
