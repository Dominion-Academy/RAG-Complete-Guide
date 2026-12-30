from src.components.llm import SyncOpenAILikeLLM
from src.meta_architectures.adaptive_rag import AdaptiveRAG, QueryRouter
from src.modules.meta_architectures.common import create_helpdesk_retriever
from src.settings import settings
from src.utils import create_llm

QUESTIONS = [
    "Сколько будет 2 + 2?",
    "Кто основал компанию и в каком году?",
]


def main() -> None:
    retriever = create_helpdesk_retriever()
    llm = create_llm()
    rag = AdaptiveRAG(QueryRouter(llm), llm, retriever)

    for question in QUESTIONS:
        print(f"\n=== Вопрос: {question} ===")
        answer = rag.generate(question)
        print(f"Маршрут: {answer.route}")
        print(f"Причина: {answer.reason}")
        print(f"Документов: {len(answer.documents)}")
        print(f"Ответ: {answer.text}")


if __name__ == "__main__":
    main()
