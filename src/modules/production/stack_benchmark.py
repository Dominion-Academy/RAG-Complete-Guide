import argparse
import csv
from pathlib import Path
import time

import numpy as np

from src.components.rerankers import FastEmbedReranker
from src.modules.production.common import create_helpdesk_retriever, create_llm
from src.production.pipeline import build_generation_messages


EVALUATION_PATH = Path(__file__).resolve().parents[2] / "datasets" / "ai_helpdesk" / "evaluation.csv"


def load_questions(limit: int) -> list[str]:
    with EVALUATION_PATH.open(encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        questions = [row["question"].strip() for row in reader if row.get("question", "").strip()]
    return questions[:limit]


def percentile(values: list[float], value: float) -> float:
    if not values:
        return 0.0
    return float(np.percentile(values, value))


def main() -> None:
    parser = argparse.ArgumentParser(description="Замер базового стека Production RAG на вопросах AI HelpDesk")
    parser.add_argument("--limit", type=int, default=5, help="Сколько вопросов из evaluation.csv взять")
    parser.add_argument("--top-k", type=int, default=5, help="Сколько документов доставать из Qdrant")
    parser.add_argument("--input-price-per-1k", type=float, default=None, help="Цена за 1000 входных токенов")
    parser.add_argument("--output-price-per-1k", type=float, default=None, help="Цена за 1000 выходных токенов")
    args = parser.parse_args()

    questions = load_questions(args.limit)
    if not questions:
        raise SystemExit("В evaluation.csv нет вопросов")

    retriever = create_helpdesk_retriever()
    llm = create_llm()
    reranker = FastEmbedReranker()

    retrieval_times: list[float] = []
    rerank_times: list[float] = []
    generation_times: list[float] = []
    total_times: list[float] = []
    input_tokens: list[int] = []
    output_tokens: list[int] = []

    print("Замер базового стека Production RAG")
    print(f"Вопросов: {len(questions)}, top_k={args.top_k}")
    for index, question in enumerate(questions, start=1):
        retrieval_started = time.perf_counter()
        documents = retriever.retrieve(question, args.top_k)
        retrieval_ms = (time.perf_counter() - retrieval_started) * 1000

        if documents:
            rerank_started = time.perf_counter()
            reranked_documents = reranker.rerank(question, documents, top_k=min(3, len(documents)))
            rerank_ms = (time.perf_counter() - rerank_started) * 1000
        else:
            reranked_documents = []
            rerank_ms = 0.0

        messages = build_generation_messages(question, reranked_documents, max_chars=8000)
        generation_started = time.perf_counter()
        answer = llm.generate_answer(messages)
        generation_ms = (time.perf_counter() - generation_started) * 1000
        total_ms = retrieval_ms + rerank_ms + generation_ms

        retrieval_times.append(retrieval_ms)
        rerank_times.append(rerank_ms)
        generation_times.append(generation_ms)
        total_times.append(total_ms)
        input_tokens.append(answer.input_tokens)
        output_tokens.append(answer.output_tokens)

        print(
            f"{index:>2}. retrieval={retrieval_ms:7.1f}ms rerank={rerank_ms:7.1f}ms "
            f"generation={generation_ms:7.1f}ms total={total_ms:7.1f}ms "
            f"tokens=({answer.input_tokens}, {answer.output_tokens}) docs={len(reranked_documents)}"
        )

    print("\nСводка:")
    for name, values in (
        ("retrieval", retrieval_times),
        ("rerank", rerank_times),
        ("generation", generation_times),
        ("total", total_times),
    ):
        print(f"{name:>10}: p50={percentile(values, 50):7.1f}ms p95={percentile(values, 95):7.1f}ms")
    mean_input = float(np.mean(input_tokens))
    mean_output = float(np.mean(output_tokens))
    print(f"Средние токены: input={mean_input:.1f}, output={mean_output:.1f}")

    if args.input_price_per_1k is not None and args.output_price_per_1k is not None:
        mean_cost = mean_input / 1000 * args.input_price_per_1k + mean_output / 1000 * args.output_price_per_1k
        print(f"Оценка стоимости запроса по вашему тарифу: {mean_cost:.6f}")
    else:
        print(
            "Стоимость не рассчитана: передайте --input-price-per-1k и --output-price-per-1k "
            "по тарифу вашего провайдера; стоимость = input_tokens/1000 * цена + output_tokens/1000 * цена."
        )
    print("Замеры зависят от провайдера LLM, прогрева моделей и загрузки Qdrant.")


if __name__ == "__main__":
    main()
