from dataclasses import replace
import hashlib
import json
import logging
import struct
import time
from typing import Any

from redis import Redis
from redis.exceptions import ResponseError

from src.components.embeddings import BaseEmbeddingsModel
from src.components.knowledge_storage import Document
from src.production.pipeline import RAGAnswer, RAGPipeline
from src.production.tracing import NoOpTracer, Tracer


logger = logging.getLogger(__name__)


def _serialize_answer(answer: RAGAnswer) -> dict[str, Any]:
    return {
        "documents": [document.model_dump(mode="json") for document in answer.documents],
        "input_tokens": answer.input_tokens,
        "output_tokens": answer.output_tokens,
    }


class RedisSemanticCache:
    def __init__(
        self,
        redis_url: str,
        embeddings_model: BaseEmbeddingsModel,
        name: str = "production_rag_cache",
        distance_threshold: float = 0.1,
        ttl_seconds: int | None = 3600,
        refresh_ttl_on_hit: bool = True,
    ) -> None:
        self._embeddings_model = embeddings_model
        self._vector_size = embeddings_model.size
        self._client = Redis.from_url(redis_url, decode_responses=True)
        self._name = name
        self._distance_threshold = distance_threshold
        self._ttl_seconds = ttl_seconds
        self._refresh_ttl_on_hit = refresh_ttl_on_hit
        self._ensure_index()

    def _ensure_index(self) -> None:
        try:
            self._client.execute_command("FT.INFO", self._name)
            return
        except ResponseError as error:
            if "unknown index" not in str(error).lower():
                raise
        self._client.execute_command(
            "FT.CREATE", self._name, "ON", "HASH", "PREFIX", 1, f"{self._name}:",
            "SCHEMA", "prompt_vector", "VECTOR", "FLAT", 6,
            "TYPE", "FLOAT32", "DIM", self._vector_size, "DISTANCE_METRIC", "COSINE",
        )

    def _vector(self, text: str) -> bytes:
        values = [float(value) for value in self._embeddings_model.embed_query(text)]
        return struct.pack(f"<{len(values)}f", *values)

    def lookup(self, query: str) -> RAGAnswer | None:
        response = self._client.execute_command(
            "FT.SEARCH", self._name, "*=>[KNN 1 @prompt_vector $vector AS distance]",
            "PARAMS", 2, "vector", self._vector(query),
            "RETURN", 3, "response", "metadata", "distance",
            "DIALECT", 2,
        )
        results = response.get("results", [])
        if not results:
            return None
        result = results[0]
        fields = result.get("extra_attributes", {})
        if "distance" not in fields or "response" not in fields:
            return None
        distance = float(fields["distance"])
        if distance > self._distance_threshold:
            return None
        if self._refresh_ttl_on_hit and self._ttl_seconds is not None:
            self._client.expire(result["id"], self._ttl_seconds)
        metadata = json.loads(fields.get("metadata", "{}"))
        return RAGAnswer(
            text=fields["response"],
            documents=[Document.model_validate(item) for item in metadata.get("documents", [])],
            cache_hit=True,
            metadata={
                "cache_lookup": "hit",
                "distance": distance,
                "saved_input_tokens": int(metadata.get("input_tokens", 0)),
                "saved_output_tokens": int(metadata.get("output_tokens", 0)),
            },
        )

    def store(self, query: str, answer: RAGAnswer) -> None:
        key = f"{self._name}:{hashlib.sha256(query.encode('utf-8')).hexdigest()}"
        self._client.hset(
            key,
            mapping={
                "prompt": query,
                "response": answer.text,
                "metadata": json.dumps(_serialize_answer(answer), ensure_ascii=False),
                "prompt_vector": self._vector(query),
            },
        )
        if self._ttl_seconds is None:
            self._client.persist(key)
        else:
            self._client.expire(key, self._ttl_seconds)

    def clear(self) -> None:
        keys = list(self._client.scan_iter(match=f"{self._name}:*"))
        if keys:
            self._client.delete(*keys)


class CachedPipeline:
    def __init__(
        self,
        inner: RAGPipeline,
        cache: RedisSemanticCache,
        tracer: Tracer | None = None,
    ) -> None:
        self._inner = inner
        self._cache = cache
        self._tracer = tracer or NoOpTracer()

    def generate(self, query: str) -> RAGAnswer:
        started = time.perf_counter()
        lookup_error: Exception | None = None
        hit: RAGAnswer | None = None
        with self._tracer.span("cache.lookup", span_type="TASK") as span:
            try:
                hit = self._cache.lookup(query)
            except Exception as error:
                lookup_error = error
                logger.warning("Semantic cache lookup failed: %s", error)
            lookup_ms = (time.perf_counter() - started) * 1000
            span.set_attribute("cache_hit", hit is not None)
            if hit is not None:
                distance = hit.metadata.get("distance", 1.0)
                span.set_attribute("distance", distance)
                span.set_outputs({"cache_hit": True, "distance": distance})

        if hit is not None:
            return replace(hit, timings_ms={"cache.lookup": lookup_ms})

        answer = self._inner.generate(query)
        metadata = {**answer.metadata, "cache_lookup": "miss"}
        if lookup_error is not None:
            metadata["cache_lookup"] = "error"
            metadata["cache_error"] = type(lookup_error).__name__
        timings = {**answer.timings_ms, "cache.lookup": lookup_ms}
        result = replace(answer, metadata=metadata, timings_ms=timings)
        if result.degraded:
            return result

        store_started = time.perf_counter()
        with self._tracer.span("cache.store", span_type="TASK") as span:
            try:
                self._cache.store(query, result)
                span.set_outputs({"stored": True})
            except Exception as error:
                logger.warning("Semantic cache store failed: %s", error)
                metadata["cache_lookup"] = "store_error"
                metadata["cache_error"] = type(error).__name__
                span.set_attribute("error", type(error).__name__)
                span.set_outputs({"stored": False})
        timings["cache.store"] = (time.perf_counter() - store_started) * 1000
        return replace(result, metadata=metadata, timings_ms=timings)
