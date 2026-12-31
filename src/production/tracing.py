from abc import ABC, abstractmethod
from collections.abc import Callable, Iterator
from contextlib import AbstractContextManager, contextmanager
from typing import TYPE_CHECKING, Any

import mlflow
from mlflow import MlflowClient
from mlflow.entities.span_status import SpanStatusCode
from src.settings import settings

if TYPE_CHECKING:
    from src.production.pipeline import RAGAnswer


class Span(ABC):
    @abstractmethod
    def set_attribute(self, key: str, value: Any) -> None: ...

    @abstractmethod
    def set_inputs(self, inputs: Any) -> None: ...

    @abstractmethod
    def set_outputs(self, outputs: Any) -> None: ...

    @abstractmethod
    def record_exception(self, error: BaseException) -> None: ...

    @abstractmethod
    def set_error(self) -> None: ...


class Tracer(ABC):
    @abstractmethod
    def span(
        self,
        name: str,
        span_type: str = "UNKNOWN",
        attributes: dict[str, Any] | None = None,
    ) -> AbstractContextManager[Span]: ...

    @abstractmethod
    def current_trace_id(self) -> str | None: ...


class _NoOpSpan(Span):
    def set_attribute(self, key: str, value: Any) -> None:
        _ = (key, value)

    def set_inputs(self, inputs: Any) -> None:
        _ = inputs

    def set_outputs(self, outputs: Any) -> None:
        _ = outputs

    def record_exception(self, error: BaseException) -> None:
        _ = error

    def set_error(self) -> None:
        return None


class NoOpTracer(Tracer):
    @contextmanager
    def span(
        self,
        name: str,
        span_type: str = "UNKNOWN",
        attributes: dict[str, Any] | None = None,
    ) -> Iterator[Span]:
        _ = (name, span_type, attributes)
        yield _NoOpSpan()

    def current_trace_id(self) -> str | None:
        return None


class _MLflowSpan(Span):
    def __init__(self, span: Any) -> None:
        self._span = span

    def set_attribute(self, key: str, value: Any) -> None:
        self._span.set_attribute(key, value)

    def set_inputs(self, inputs: Any) -> None:
        self._span.set_inputs(inputs)

    def set_outputs(self, outputs: Any) -> None:
        self._span.set_outputs(outputs)

    def record_exception(self, error: BaseException) -> None:
        self._span.record_exception(error)

    def set_error(self) -> None:
        self._span.set_status(SpanStatusCode.ERROR)


class MLflowTracer(Tracer):
    @contextmanager
    def span(
        self,
        name: str,
        span_type: str = "UNKNOWN",
        attributes: dict[str, Any] | None = None,
    ) -> Iterator[Span]:
        with mlflow.start_span(name=name, span_type=span_type, attributes=attributes or {}) as live_span:
            wrapped = _MLflowSpan(live_span)
            try:
                yield wrapped
            except Exception as error:
                wrapped.record_exception(error)
                wrapped.set_error()
                raise

    def current_trace_id(self) -> str | None:
        active_span = mlflow.get_current_active_span()
        if active_span is not None:
            return active_span.trace_id
        return mlflow.get_last_active_trace_id(thread_local=True)


def setup_mlflow_tracing(
    tracking_uri: str | None = None,
    experiment_name: str | None = None,
    enable_openai_autolog: bool = False,
) -> MLflowTracer:

    resolved_uri = tracking_uri or settings.production.MLFLOW_TRACKING_URI
    resolved_experiment = experiment_name or settings.production.MLFLOW_EXPERIMENT
    mlflow.set_tracking_uri(resolved_uri)
    client = MlflowClient(tracking_uri=resolved_uri)
    experiment = client.get_experiment_by_name(resolved_experiment)
    if experiment is None:
        client.create_experiment(resolved_experiment)
    mlflow.set_experiment(experiment_name=resolved_experiment)
    if enable_openai_autolog:
        mlflow.openai.autolog()
    return MLflowTracer()


class TracedPipeline:
    def __init__(
        self,
        inner: Any,
        tracer: Tracer,
        redact: Callable[[str], str] | None = None,
    ) -> None:
        self._inner = inner
        self._tracer = tracer
        self._redact = redact

    def generate(self, query: str, **kwargs: Any) -> "RAGAnswer":
        with self._tracer.span("rag.request", span_type="CHAIN") as span:
            if self._redact is not None:
                span.set_inputs({"query": self._redact(query)})
            else:
                span.set_inputs({"query_length": len(query)})
            answer = self._inner.generate(query, **kwargs)
            span.set_attribute("cache_hit", answer.cache_hit)
            span.set_attribute("degraded", answer.degraded)
            span.set_attribute("documents_count", len(answer.documents))
            span.set_attribute("input_tokens", answer.input_tokens)
            span.set_attribute("output_tokens", answer.output_tokens)
            outputs: dict[str, Any] = {
                "documents_count": len(answer.documents),
                "cache_hit": answer.cache_hit,
                "degraded": answer.degraded,
                "input_tokens": answer.input_tokens,
                "output_tokens": answer.output_tokens,
                "answer_length": len(answer.text),
            }
            if self._redact is not None:
                outputs["answer"] = self._redact(answer.text)
            span.set_outputs(outputs)
            return answer
