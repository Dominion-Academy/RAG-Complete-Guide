import ast
import operator

from src.components.knowledge_storage import SimpleRetriever
from src.components.llm import SyncOpenAILikeLLM
from src.components.utils import format_documents
from src.meta_architectures.agentic_rag import AgenticRAG, AgentTool
from src.modules.meta_architectures.common import create_helpdesk_retriever
from src.settings import settings
from src.utils import create_llm

QUESTION = "В каком году основана AI HelpDesk? Возведи этот год в степень 5."


def calculator(expression: str) -> str:
    try:
        return str(eval(expression))
    except (SyntaxError, ValueError, ZeroDivisionError) as error:
        return f"Ошибка калькулятора: {error}"


def main() -> None:
    llm = create_llm()
    retriever = create_helpdesk_retriever()
    tools = [
        AgentTool(
            name="search_docs",
            description="Ищет факты в документации AI HelpDesk по поисковому запросу.",
            run=lambda query: format_documents(retriever.retrieve(query, top_k=2), max_chars=2000),
        ),
        AgentTool(
            name="calculator",
            description="Вычисляет арифметическое выражение, например 2021-2019.",
            run=calculator,
        ),
    ]
    rag = AgenticRAG(llm, tools)

    answer = rag.generate(QUESTION)
    for index, step in enumerate(answer.steps, start=1):
        observation = (step.observation or "Без результата")[:300]
        print(f"{index}. {step.action}(name={step.tool_name}, input={step.tool_input!r}) -> {observation}")
    print(f"\nОтвет: {answer.text}")


if __name__ == "__main__":
    main()
