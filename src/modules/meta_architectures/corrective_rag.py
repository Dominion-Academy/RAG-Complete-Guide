from src.components.llm import SyncOpenAILikeLLM
from src.meta_architectures.corrective_rag import CorrectiveRAG
from src.modules.meta_architectures.common import create_helpdesk_retriever
from src.settings import settings
from src.utils import create_llm

QUESTION = "Какой отдел придумал протокол про эмодзи?"


def main() -> None:
    llm = create_llm()
    retriever = create_helpdesk_retriever()
    rag = CorrectiveRAG(llm, retriever)

    answer = rag.generate(QUESTION)
    print(f"Метка: {answer.label}")
    print(f"Использованный запрос: {answer.query_used}")
    print(f"Документов: {len(answer.documents)}")
    print(f"Источники: {[document.metadata.get('source') for document in answer.documents]}")
    print(f"Ответ: {answer.text}")


if __name__ == "__main__":
    main()
