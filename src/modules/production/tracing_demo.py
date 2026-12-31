import mlflow

from src.components.embeddings import FastEmbedEmbeddingsModel
from src.modules.production.common import create_helpdesk_retriever, EMBEDDING_MODEL
from src.production.pipeline import RAGPipeline
from src.production.semantic_cache import CachedPipeline, RedisSemanticCache
from src.production.tracing import TracedPipeline, setup_mlflow_tracing
from src.settings import settings
from src.utils import create_llm

QUESTION = "Кто такой бородавочник Debug?"


def main() -> None:
    tracer = setup_mlflow_tracing(enable_openai_autolog=True)
    experiment = mlflow.get_experiment_by_name(settings.production.MLFLOW_EXPERIMENT)
    experiment_id = experiment.experiment_id if experiment is not None else "0"
    cache = RedisSemanticCache(
        redis_url=settings.production.REDIS_URL,
        embeddings_model=FastEmbedEmbeddingsModel(model_name=EMBEDDING_MODEL),
        name="production_rag_tracing_cache",
        distance_threshold=0.3,
        ttl_seconds=3600,
    )
    cache.clear()
    pipeline = RAGPipeline(create_llm(), create_helpdesk_retriever(), tracer=tracer)
    cached = CachedPipeline(pipeline, cache, tracer=tracer)
    traced = TracedPipeline(cached, tracer)

    for index, query in enumerate([QUESTION, QUESTION], start=1):
        answer = traced.generate(query)
        trace_id = tracer.current_trace_id()
        print(f"\n=== Запрос {index}: {query} ===")
        print(f"cache_hit: {answer.cache_hit}")
        print(f"degraded: {answer.degraded}")
        print(f"documents: {len(answer.documents)}")
        print(f"tokens: input={answer.input_tokens}, output={answer.output_tokens}")
        print(f"trace_id: {trace_id}")
        print(f"MLflow UI: http://localhost:5000/#/experiments/{experiment_id}/traces/{trace_id}")
        print(f"answer: {answer.text[:200]}")

    flush = getattr(mlflow, "flush_trace_async_logging", None)
    if callable(flush):
        flush()
    print(f"\nЭксперимент MLflow: {settings.production.MLFLOW_EXPERIMENT}")
    print("Откройте http://localhost:5000 и найдите трейсы в эксперименте.")


if __name__ == "__main__":
    main()
