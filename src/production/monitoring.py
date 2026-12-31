import time
from typing import Any

from prometheus_client import REGISTRY, CollectorRegistry, Counter, Histogram, start_http_server

from src.production.pipeline import RAGAnswer


class RagMetrics:
    def __init__(self, registry: CollectorRegistry | None = None) -> None:
        self.registry = registry or REGISTRY
        self.requests_total = Counter(
            "rag_requests_total",
            "Количество запросов Production RAG",
            ["status", "cache_hit", "degraded"],
            registry=self.registry,
        )
        self.request_duration_seconds = Histogram(
            "rag_request_duration_seconds",
            "Полная длительность запроса Production RAG в секундах",
            registry=self.registry,
        )
        self.stage_duration_seconds = Histogram(
            "rag_stage_duration_seconds",
            "Длительность этапов запроса Production RAG в секундах",
            ["stage"],
            registry=self.registry,
        )
        self.llm_tokens_total = Counter(
            "rag_llm_tokens_total",
            "Количество токенов LLM в запросах Production RAG",
            ["kind"],
            registry=self.registry,
        )
        self.retrieval_documents = Histogram(
            "rag_retrieval_documents",
            "Количество документов, найденных или возвращённых запросом",
            buckets=(0, 1, 2, 3, 5, 10, 20),
            registry=self.registry,
        )
        self.empty_retrieval_total = Counter(
            "rag_empty_retrieval_total",
            "Количество запросов без найденных документов",
            registry=self.registry,
        )
        self.guardrail_blocks_total = Counter(
            "rag_guardrail_blocks_total",
            "Количество запросов, заблокированных guardrails",
            ["stage"],
            registry=self.registry,
        )

    def observe_answer(self, answer: RAGAnswer, duration_seconds: float) -> None:
        self.requests_total.labels(
            status="ok",
            cache_hit="true" if answer.cache_hit else "false",
            degraded="true" if answer.degraded else "false",
        ).inc()
        self.request_duration_seconds.observe(duration_seconds)
        for stage, duration_ms in answer.timings_ms.items():
            self.stage_duration_seconds.labels(stage=stage).observe(duration_ms / 1000.0)
        if answer.input_tokens > 0:
            self.llm_tokens_total.labels(kind="input").inc(answer.input_tokens)
        if answer.output_tokens > 0:
            self.llm_tokens_total.labels(kind="output").inc(answer.output_tokens)
        self.retrieval_documents.observe(len(answer.documents))
        if not answer.documents and not answer.cache_hit and not answer.metadata.get("blocked"):
            self.empty_retrieval_total.inc()
        if answer.metadata.get("blocked"):
            stage = str(answer.metadata.get("blocked_stage") or "guardrails")
            self.guardrail_blocks_total.labels(stage=stage).inc()

    def observe_error(self, stage: str = "request") -> None:
        _ = stage
        self.requests_total.labels(status="error", cache_hit="false", degraded="false").inc()


class MonitoredPipeline:
    def __init__(self, inner: Any, metrics: RagMetrics) -> None:
        self._inner = inner
        self._metrics = metrics

    def generate(self, query: str, **kwargs: Any) -> RAGAnswer:
        started = time.perf_counter()
        try:
            answer = self._inner.generate(query, **kwargs)
        except Exception:
            self._metrics.observe_error("request")
            raise
        duration_seconds = time.perf_counter() - started
        self._metrics.observe_answer(answer, duration_seconds)
        return answer


def start_metrics_server(metrics: RagMetrics, port: int) -> None:
    start_http_server(port=port, registry=metrics.registry)
