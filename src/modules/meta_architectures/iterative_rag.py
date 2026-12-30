from src.components.llm import SyncOpenAILikeLLM
from src.meta_architectures.iterative_rag import IterativeRAG
from src.modules.meta_architectures.common import create_helpdesk_retriever
from src.settings import settings
from src.utils import create_llm

QUESTION = "Какой отдел придумал протокол про эмодзи и какая вакансия требует знания структуры хайку 5-7-5?"


def main() -> None:
    llm = create_llm()
    retriever = create_helpdesk_retriever()
    rag = IterativeRAG(llm, retriever, max_iterations=3)

    answer = rag.generate(QUESTION)
    for index, step in enumerate(answer.steps, start=1):
        sources = [document.metadata.get("source") for document in step.documents]
        print(
            f"Раунд {index}: запрос={step.query!r}, документов={len(step.documents)}, "
            f"источники={sources}, достаточно={step.sufficient}"
        )
    print(f"\nОтвет: {answer.text}")


if __name__ == "__main__":
    main()
