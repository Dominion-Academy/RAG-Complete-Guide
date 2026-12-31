import argparse
import time

from prometheus_client import generate_latest

from src.components.embeddings import FastEmbedEmbeddingsModel
from src.modules.production.common import EMBEDDING_MODEL, create_helpdesk_retriever
from src.production.monitoring import MonitoredPipeline, RagMetrics, start_metrics_server
from src.production.pipeline import RAGPipeline
from src.production.semantic_cache import CachedPipeline, RedisSemanticCache
from src.settings import settings
from src.utils import create_llm


QUESTIONS = [
    "Кто такой бородавочник Debug?",
    "Кто такой бородавочник Debug?",
    "Кто основал AI HelpDesk?",
    "Какие ценности исповедует команда AI HelpDesk?",
]


def main() -> None:
    parser = argparse.ArgumentParser(description="Демо технического мониторинга Production RAG")
    parser.add_argument("--serve-seconds", type=int, default=60, help="Сколько секунд держать /metrics доступным")
    args = parser.parse_args()

    metrics = RagMetrics()
    start_metrics_server(metrics, settings.production.METRICS_PORT)
    cache = RedisSemanticCache(
        redis_url=settings.production.REDIS_URL,
        embeddings_model=FastEmbedEmbeddingsModel(model_name=EMBEDDING_MODEL),
        name="production_rag_monitoring_cache",
        distance_threshold=0.3,
        ttl_seconds=3600,
    )
    cache.clear()
    pipeline = CachedPipeline(RAGPipeline(create_llm(), create_helpdesk_retriever()), cache)
    monitored = MonitoredPipeline(pipeline, metrics)

    for question in QUESTIONS:
        started = time.perf_counter()
        answer = monitored.generate(question)
        duration_ms = (time.perf_counter() - started) * 1000
        print(
            f"Вопрос: {question}\n"
            f"  cache_hit={answer.cache_hit}, degraded={answer.degraded}, "
            f"duration_ms={duration_ms:.1f}, documents={len(answer.documents)}, "
            f"tokens=({answer.input_tokens}, {answer.output_tokens})"
        )

    metrics_text = generate_latest(metrics.registry).decode("utf-8")
    metric_lines = [
        line
        for line in metrics_text.splitlines()
        if line.startswith(
            ("rag_requests_total{", "rag_llm_tokens_total{", "rag_empty_retrieval_total ", "rag_guardrail_blocks_total{")
        )
    ]
    print("\n=== Метрики (фрагмент /metrics) ===")
    for line in metric_lines:
        print(line)
    print(f"\nМетрики доступны на http://localhost:{settings.production.METRICS_PORT}/metrics")
    print("Prometheus targets: http://localhost:9092/targets")
    print("Grafana dashboard: http://localhost:3001/d/production-rag/production-rag")
    if args.serve_seconds > 0:
        print(f"Эндпоинт /metrics будет доступен ещё {args.serve_seconds} секунд.")
        time.sleep(args.serve_seconds)


if __name__ == "__main__":
    main()
