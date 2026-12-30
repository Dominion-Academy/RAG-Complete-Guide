from src.components.llm import SyncOpenAILikeLLM
from src.components.rerankers import FastEmbedReranker
from src.meta_architectures.all_data_in_context import AllDataInContextRAG, CompressedContextRAG
from src.modules.meta_architectures.common import load_helpdesk_documents
from src.settings import settings


QUESTION = "Кто основал AI HelpDesk и в каком году?"


def main() -> None:
    documents = load_helpdesk_documents()
    llm = SyncOpenAILikeLLM(
        base_url=settings.llm.BASE_URL,
        api_key=settings.llm.API_KEY,
        model=settings.llm.MODEL,
        common_parameters={"temperature": 0},
    )
    print(f"Документов: {len(documents)}, символов: {sum(len(doc.text) for doc in documents)}")

    full_rag = AllDataInContextRAG(llm)
    full_answer = full_rag.generate(QUESTION, documents)
    print(f"\n=== All Data in Context (input tokens: {full_answer.input_tokens}) ===")
    print(full_answer.content)

    compressed_rag = CompressedContextRAG(llm, FastEmbedReranker(), max_chars=8000)
    selected = compressed_rag.select(QUESTION, documents)
    print(f"\n=== Сжатый контекст: {len(selected)} документов, {sum(len(doc.text) for doc in selected)} символов ===")
    for index, document in enumerate(selected, start=1):
        print(f"[{index}] {document.metadata.get('source')} ({len(document.text)} символов)")

    compressed_answer = compressed_rag.generate(QUESTION, documents)
    print(f"\n=== Сжатый контекст (input tokens: {compressed_answer.input_tokens}) ===")
    print(compressed_answer.content)


if __name__ == "__main__":
    main()
