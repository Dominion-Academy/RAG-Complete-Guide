import time

from src.modules.production.common import create_helpdesk_retriever
from src.production.chat import ChatRAG, FollowUpRewriter, InMemoryChatHistory
from src.production.pipeline import RAGPipeline
from src.utils import create_llm


QUESTIONS = [
    "Кто такой Дебаг?",
    "А когда он появился в компании?",
    "А какой у него характер?",
    "Какие вакансии открыты в AI HelpDesk?",
]


def main() -> None:
    session_id = f"demo-session-{time.time()}"
    history = InMemoryChatHistory()
    llm = create_llm()
    rag = ChatRAG(
        RAGPipeline(llm, create_helpdesk_retriever()),
        history,
        FollowUpRewriter(llm),
    )

    for question in QUESTIONS:
        answer = rag.ask(session_id, question)
        print(f"\n=== Вопрос: {question} ===")
        print(f"Поисковый запрос: {answer.rewritten_query}")
        print(f"Переписан: {answer.rewritten}")
        print(f"Токены: {answer.input_tokens}/{answer.output_tokens}")
        print(f"Ответ: {answer.text}")

    print("\n=== История сессии ===")
    for message in history.get_last_messages(session_id, 10):
        print(f"{message['role']}: {message['content'][:120] + "..."}")


if __name__ == "__main__":
    main()
