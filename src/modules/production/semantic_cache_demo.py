from src.components.embeddings import FastEmbedEmbeddingsModel
from src.modules.production.common import create_helpdesk_retriever, EMBEDDING_MODEL
from src.production.pipeline import RAGPipeline
from src.production.semantic_cache import CachedPipeline, RedisSemanticCache
from src.settings import settings
from src.utils import create_llm

QUESTIONS = [
    "Кто такой бородавочник Debug?",
    "Кто талисман компании Debug?",
    "Какие вакансии открыты в AI HelpDesk?",
]


def main() -> None:
    embeddings = FastEmbedEmbeddingsModel(model_name=EMBEDDING_MODEL)
    cache = RedisSemanticCache(
        redis_url=settings.production.REDIS_URL,
        embeddings_model=embeddings,
        name="production_rag_cache_demo",
        distance_threshold=0.3,
        ttl_seconds=3600,
    )
    cache.clear()
    rag = CachedPipeline(RAGPipeline(create_llm(), create_helpdesk_retriever()), cache)

    hits = 0
    for question in QUESTIONS:
        answer = rag.generate(question)
        hits += int(answer.cache_hit)
        print(f"\n=== Вопрос: {question} ===")
        print(f"cache_hit: {answer.cache_hit}")
        print(f"cache_lookup: {answer.metadata.get('cache_lookup')}")
        print(f"documents: {len(answer.documents)}")
        print(f"tokens: input={answer.input_tokens}, output={answer.output_tokens}")
        print(
            "saved_tokens: "
            f"input={answer.metadata.get('saved_input_tokens', 0)}, "
            f"output={answer.metadata.get('saved_output_tokens', 0)}"
        )
        if "distance" in answer.metadata:
            print(f"distance: {answer.metadata['distance']:.4f}")
        if "cache_error" in answer.metadata:
            print(f"cache_error: {answer.metadata['cache_error']}")
        print(f"answer: {answer.text[:200]}")
    print(f"\nПопаданий кэша: {hits} из {len(QUESTIONS)}")


if __name__ == "__main__":
    main()
