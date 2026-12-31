import argparse
from collections import Counter
import random
import time
from typing import Any

from src.components.knowledge_storage import Document
from src.production.monitoring import MonitoredPipeline, RagMetrics, start_metrics_server
from src.production.pipeline import RAGAnswer
from src.settings import settings


SCENARIO_WEIGHTS = {
    "normal": 42,
    "cache_hit": 30,
    "empty_retrieval": 10,
    "degraded": 8,
    "guardrail_block": 5,
    "error": 5,
}
OUTCOMES = tuple(SCENARIO_WEIGHTS)


class FakePipeline:
    def __init__(self, rng: random.Random) -> None:
        self._rng = rng

    def _documents(self, count: int) -> list[Document]:
        return [
            Document(
                text=f"Синтетический документ {index}",
                metadata={"source": "synthetic.md", "title": f"Документ {index}"},
            )
            for index in range(1, count + 1)
        ]

    def _timings(self) -> dict[str, float]:
        return {
            "cache.lookup": self._rng.uniform(4.0, 25.0),
            "retrieval": self._rng.uniform(80.0, 350.0),
            "generation": self._rng.uniform(600.0, 2200.0),
            "cache.store": self._rng.uniform(2.0, 15.0),
        }

    def generate(self, query: str, **kwargs: Any) -> RAGAnswer:
        _ = (query, kwargs)
        scenario = self._rng.choices(
            list(SCENARIO_WEIGHTS),
            weights=list(SCENARIO_WEIGHTS.values()),
            k=1,
        )[0]
        if scenario == "error":
            raise RuntimeError("Синтетическая ошибка LLM-провайдера")
        if scenario == "cache_hit":
            return RAGAnswer(
                text="Синтетический ответ из кэша.",
                documents=self._documents(5),
                cache_hit=True,
                metadata={
                    "cache_lookup": "hit",
                    "distance": round(self._rng.uniform(0.01, 0.25), 4),
                },
                timings_ms={"cache.lookup": self._rng.uniform(4.0, 25.0)},
            )
        if scenario == "empty_retrieval":
            return RAGAnswer(
                text="В найденном контексте нет данных для ответа.",
                documents=[],
                input_tokens=self._rng.randint(500, 900),
                output_tokens=self._rng.randint(10, 80),
                metadata={"cache_lookup": "miss"},
                timings_ms=self._timings(),
            )
        if scenario == "degraded":
            return RAGAnswer(
                text="Сервис временно недоступен. Попробуйте повторить запрос позже.",
                documents=self._documents(self._rng.randint(3, 5)),
                degraded=True,
                metadata={
                    "stage": "generation",
                    "attempts_llm": 3,
                    "error_llm": "TimeoutError: симуляция ошибки провайдера",
                },
                timings_ms=self._timings(),
            )
        if scenario == "guardrail_block":
            return RAGAnswer(
                text="Запрос отклонён правилами безопасности.",
                documents=[],
                metadata={
                    "blocked": True,
                    "blocked_stage": self._rng.choice(["input", "output", "retrieval"]),
                },
            )
        return RAGAnswer(
            text="Синтетический ответ Production RAG.",
            documents=self._documents(self._rng.randint(3, 5)),
            input_tokens=self._rng.randint(1300, 2100),
            output_tokens=self._rng.randint(40, 400),
            metadata={"cache_lookup": "miss"},
            timings_ms=self._timings(),
        )


def classify(answer: RAGAnswer) -> str:
    if answer.metadata.get("blocked"):
        return "guardrail_block"
    if answer.degraded:
        return "degraded"
    if answer.cache_hit:
        return "cache_hit"
    if not answer.documents:
        return "empty_retrieval"
    return "normal"


def print_summary(total: int, counts: Counter[str], elapsed: float) -> None:
    details = ", ".join(f"{name}={counts[name]}" for name in OUTCOMES)
    print(f"Запросов: {total} за {elapsed:.1f} с ({details})", flush=True)


def main() -> None:
    parser = argparse.ArgumentParser(description="Генератор фейковой активности для мониторинга Production RAG")
    parser.add_argument("--interval", type=float, default=0.5, help="Пауза между запросами в секундах")
    parser.add_argument("--requests", type=int, default=0, help="Сколько запросов сгенерировать; 0 — без ограничения")
    parser.add_argument("--seed", type=int, default=None, help="Seed генератора случайных чисел")
    parser.add_argument("--port", type=int, default=settings.production.METRICS_PORT, help="Порт эндпоинта /metrics")
    parser.add_argument("--report-every", type=float, default=5.0, help="Как часто печатать сводку, в секундах")
    args = parser.parse_args()

    metrics = RagMetrics()
    try:
        start_metrics_server(metrics, args.port)
    except OSError as error:
        print(f"Не удалось открыть порт {args.port}: {error}. Остановите monitoring_demo.py или укажите другой --port.")
        raise SystemExit(1) from error

    rng = random.Random(args.seed)
    monitored = MonitoredPipeline(FakePipeline(rng), metrics)
    print("Синтетическая активность для мониторинга Production RAG")
    print(f"Метрики: http://localhost:{args.port}/metrics")
    print("Prometheus targets: http://localhost:9092/targets")
    print("Grafana dashboard: http://localhost:3001/d/production-rag/production-rag")
    print("Для остановки нажмите Ctrl+C.")

    counts: Counter[str] = Counter()
    total = 0
    started = time.monotonic()
    last_report = started
    try:
        while args.requests <= 0 or total < args.requests:
            try:
                answer = monitored.generate("Синтетический вопрос")
            except Exception:
                counts["error"] += 1
            else:
                counts[classify(answer)] += 1
            total += 1
            now = time.monotonic()
            if now - last_report >= args.report_every:
                print_summary(total, counts, now - started)
                last_report = now
            if args.requests <= 0 or total < args.requests:
                time.sleep(args.interval)
    except KeyboardInterrupt:
        print("\nОстановлено пользователем.")
    print_summary(total, counts, time.monotonic() - started)


if __name__ == "__main__":
    main()
