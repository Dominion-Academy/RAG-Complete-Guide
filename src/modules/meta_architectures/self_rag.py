from src.components.llm import SyncOpenAILikeLLM
from src.meta_architectures.self_rag import SelfRAG
from src.modules.meta_architectures.common import create_helpdesk_retriever
from src.settings import settings


QUESTION = "Что произойдёт, если клиент использует эмодзи из чёрного списка в негативном тикете?"


def main() -> None:
    llm = SyncOpenAILikeLLM(
        base_url=settings.llm.BASE_URL,
        api_key=settings.llm.API_KEY,
        model=settings.llm.MODEL,
        common_parameters={"temperature": 0},
    )
    retriever = create_helpdesk_retriever()
    rag = SelfRAG(llm, retriever)

    answer = rag.generate(QUESTION)
    print(f"Нужен поиск: {answer.need_retrieval}")
    print(f"Попыток: {answer.attempts}")
    print(f"Критика: relevant={answer.relevant}, supported={answer.supported}, useful={answer.useful}")
    print(f"Ответ: {answer.text}")


if __name__ == "__main__":
    main()
