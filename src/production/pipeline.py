from dataclasses import dataclass, field
import time
from typing import Any

from src.components.knowledge_storage import Document, SimpleRetriever
from src.components.llm import InputMessage, SyncOpenAILikeLLM
from src.production.tracing import NoOpTracer, Tracer


GENERATION_SYSTEM_PROMPT = (
    "You are a helpful assistant. Use the language of the user question for your entire response. "
    "Answer the user's question briefly using only the contextual data. "
    "The context is the only source of truth; if it does not contain the answer, say so."
)


@dataclass
class RAGAnswer:
    text: str
    documents: list[Document]
    input_tokens: int = 0
    output_tokens: int = 0
    cache_hit: bool = False
    degraded: bool = False
    metadata: dict[str, Any] = field(default_factory=dict)
    timings_ms: dict[str, float] = field(default_factory=dict)


def format_context(documents: list[Document], max_chars: int) -> str:
    if max_chars <= 0:
        return ""
    parts: list[str] = []
    used = 0
    for index, document in enumerate(documents, start=1):
        title = document.metadata.get("title") or document.metadata.get("source") or f"Документ {index}"
        separator = "\n\n" if parts else ""
        remaining = max_chars - used - len(separator)
        if remaining <= 0:
            break
        header = f"[{index}] {title}\n"
        if len(header) >= remaining:
            break
        text = document.text[: remaining - len(header)]
        if not text:
            break
        part = header + text
        parts.append(part)
        used += len(separator) + len(part)
    return "\n\n".join(parts)


def build_generation_messages(
    query: str,
    documents: list[Document],
    max_chars: int,
    system_prompt: str | None = None,
) -> list[InputMessage]:
    context = format_context(documents, max_chars)
    system = system_prompt or GENERATION_SYSTEM_PROMPT
    user = f"Question: {query}\n\nContext (the ONLY source of truth):\n{context}"
    return [
        InputMessage(role="system", content=system),
        InputMessage(role="user", content=user),
    ]


class RAGPipeline:
    def __init__(
        self,
        llm: SyncOpenAILikeLLM,
        retriever: SimpleRetriever,
        top_k: int = 5,
        max_chars: int = 8000,
        tracer: Tracer | None = None,
        system_prompt: str | None = None,
    ) -> None:
        self._llm = llm
        self._retriever = retriever
        self._top_k = top_k
        self._max_chars = max_chars
        self._tracer = tracer or NoOpTracer()
        self._system_prompt = system_prompt

    def generate(self, query: str) -> RAGAnswer:
        with self._tracer.span("retrieval.search", span_type="RETRIEVER", attributes={"top_k": self._top_k}) as span:
            retrieval_started = time.perf_counter()
            documents = self._retriever.retrieve(query, self._top_k)
            retrieval_ms = (time.perf_counter() - retrieval_started) * 1000
            span.set_outputs(
                {
                    "documents_count": len(documents),
                    "sources": [document.metadata.get("source") for document in documents],
                }
            )
        messages = build_generation_messages(query, documents, self._max_chars, self._system_prompt)
        with self._tracer.span("generation.llm", span_type="LLM", attributes={"documents_count": len(documents)}) as span:
            generation_started = time.perf_counter()
            answer = self._llm.generate_answer(messages)
            generation_ms = (time.perf_counter() - generation_started) * 1000
            span.set_attribute("input_tokens", answer.input_tokens)
            span.set_attribute("output_tokens", answer.output_tokens)
            span.set_outputs({"input_tokens": answer.input_tokens, "output_tokens": answer.output_tokens})

        return RAGAnswer(
            text=answer.content,
            documents=documents,
            input_tokens=answer.input_tokens,
            output_tokens=answer.output_tokens,
            metadata={"top_k": self._top_k},
            timings_ms={"retrieval": retrieval_ms, "generation": generation_ms},
        )
