from pathlib import Path

from src.modules.production.common import create_helpdesk_retriever
from src.production.chat import ChatRAG, FollowUpRewriter, InMemoryChatHistory
from src.production.pipeline import GENERATION_SYSTEM_PROMPT, RAGPipeline
from src.production.presentation import (
    CITED_GENERATION_SYSTEM_PROMPT,
    AnswerPresenter,
    RelatedQuestionsGenerator,
    render_answer_card,
    render_answer_page,
)
from src.utils import create_llm


QUESTIONS = [
    "Кто такой Дебаг?",
    "А когда он появился в компании?",
]
SESSION_ID = "answer-card-demo"
OUTPUT_PATH = Path("build/answer_card.html")
SYSTEM_PROMPT = " ".join([GENERATION_SYSTEM_PROMPT, CITED_GENERATION_SYSTEM_PROMPT])


def main() -> None:
    history = InMemoryChatHistory()
    llm = create_llm()
    rag = ChatRAG(
        RAGPipeline(llm, create_helpdesk_retriever(), system_prompt=SYSTEM_PROMPT),
        history,
        FollowUpRewriter(llm),
    )
    presenter = AnswerPresenter(RelatedQuestionsGenerator(llm))

    cards = []
    for question in QUESTIONS:
        answer = rag.ask(SESSION_ID, question)
        view = presenter.present(question, answer)
        cards.append((question, view))
        print(f"\n=== Вопрос: {question} ===")
        print(render_answer_card(view))

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    page = render_answer_page(cards)
    OUTPUT_PATH.write_text(page, encoding="utf-8")
    print(f"\nHTML-карточка: {OUTPUT_PATH.resolve().as_uri()}")


if __name__ == "__main__":
    main()
