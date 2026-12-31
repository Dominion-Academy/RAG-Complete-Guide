from typing import Any

from src.components.llm import AIAnswer, InputMessage
from src.modules.production.common import create_helpdesk_retriever
from src.production.reliability import (
    ResilientLLM,
    ResilientRAG,
    ResilientRetriever,
    RetryPolicy,
    TemplateFallbackLLM,
)
from src.utils import create_llm


class FlakyLLM:
    def __init__(self, wrapped: Any, failures: int) -> None:
        self._wrapped = wrapped
        self._failures = failures
        self.calls = 0

    def generate_answer(self, messages: list[InputMessage], **kwargs: Any) -> AIAnswer:
        self.calls += 1
        if self.calls <= self._failures:
            raise TimeoutError("симуляция таймаута LLM")
        return self._wrapped.generate_answer(messages, **kwargs)


class FailingRetriever:
    def __init__(self, message: str = "симуляция недоступности векторной БД") -> None:
        self._message = message
        self.calls = 0

    def retrieve(self, query: str, top_k: int, query_filter: Any = None) -> list[Any]:
        _ = (query, top_k, query_filter)
        self.calls += 1
        raise TimeoutError(self._message)


def print_answer(label: str, answer: Any) -> None:
    print(f"\n=== {label} ===")
    print(f"degraded: {answer.degraded}")
    print(f"attempts_retrieval: {answer.metadata.get('attempts_retrieval')}")
    print(f"attempts_llm: {answer.metadata.get('attempts_llm')}")
    print(f"error_retrieval: {answer.metadata.get('error_retrieval')}")
    print(f"error_llm: {answer.metadata.get('error_llm')}")
    print(f"documents: {len(answer.documents)}")
    print(f"answer: {answer.text[:250]}")


def main() -> None:
    question = "Кто такой бородавочник Debug?"
    base_retriever = create_helpdesk_retriever()
    real_llm = create_llm()

    flaky_retry = FlakyLLM(real_llm, failures=2)
    llm_retry = ResilientLLM(
        flaky_retry,
        policy=RetryPolicy(max_attempts=3, base_delay=0.01, max_delay=0.02, jitter=0.0),
    )
    retriever_retry = ResilientRetriever(
        base_retriever,
        policy=RetryPolicy(max_attempts=2, base_delay=0.01, max_delay=0.02, jitter=0.0),
    )
    answer = ResilientRAG(llm_retry, retriever_retry).generate(question)
    print_answer("Повтор после двух таймаутов", answer)
    print(f"вызовов primary: {flaky_retry.calls}")

    flaky_fallback = FlakyLLM(real_llm, failures=100)
    llm_fallback = ResilientLLM(
        flaky_fallback,
        fallback=TemplateFallbackLLM(),
        policy=RetryPolicy(max_attempts=2, base_delay=0.01, max_delay=0.02, jitter=0.0),
    )
    rag_fallback = ResilientRAG(llm_fallback, retriever_retry)
    answer = rag_fallback.generate(question)
    print_answer("Недоступная модель и fallback", answer)

    failing_retriever = FailingRetriever()
    resilient_failing_retriever = ResilientRetriever(
        failing_retriever,
        policy=RetryPolicy(max_attempts=2, base_delay=0.01, max_delay=0.02, jitter=0.0),
    )
    llm_unused = FlakyLLM(real_llm, failures=100)
    rag_retrieval_down = ResilientRAG(
        ResilientLLM(llm_unused, policy=RetryPolicy(max_attempts=1)),
        resilient_failing_retriever,
    )
    answer = rag_retrieval_down.generate(question)
    print_answer("Недоступный ретривер", answer)
    print(f"вызовов primary LLM: {llm_unused.calls}, вызовов ретривера: {failing_retriever.calls}")


if __name__ == "__main__":
    main()
