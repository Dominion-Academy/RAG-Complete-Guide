from src.components.knowledge_storage import Document


def repair_language_string(text: str, language: str) -> str:
    text = text.strip()
    if text.startswith(f"```{language}"):
        text = text[len(f"```{language}"):]
    elif text.startswith("```"):
        text = text[len("```"):]
    if text.endswith("```"):
        text = text[: -len("```")]
    return text.strip()


def repair_json_string(text: str) -> str:
    return repair_language_string(text, "json")

def repair_cypher_string(text: str) -> str:
    return repair_language_string(text, "cypher")


def repair_sql_string(text: str) -> str:
    return repair_language_string(text, "sql")


def deduplicate_documents(*documents_results: list[Document]) -> list[Document]:
    seen_doc_ids = set()
    final_documents = []
    for documents in documents_results:
        for document in documents:
            if document.id not in seen_doc_ids:
                seen_doc_ids.add(document.id)
                final_documents.append(document)
    return final_documents


def format_documents(documents: list[Document], max_chars: int | None = None) -> str:
    parts = []
    for index, document in enumerate(documents, start=1):
        title = document.metadata.get("title") or document.metadata.get("source") or f"Документ {index}"
        parts.append(f"[{index}] {title}\n{document.text}")
    text = "\n\n".join(parts)
    if max_chars is not None:
        return text[:max_chars]
    return text
