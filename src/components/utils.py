from src.components.knowledge_storage import Document


def repair_json_string(text: str) -> str:
    text = text.strip()
    if text.startswith("```json"):
        text = text[len("```json") :]
    elif text.startswith("```"):
        text = text[len("```") :]
    if text.endswith("```"):
        text = text[: -len("```")]
    return text.strip()


def repair_cypher_string(text: str) -> str:
    text = text.strip()
    if text.startswith("```cypher"):
        text = text[len("```cypher") :]
    elif text.startswith("```"):
        text = text[len("```") :]
    if text.endswith("```"):
        text = text[: -len("```")]
    return text.strip()


def repair_sql_string(text: str) -> str:
    new_text = text.strip()
    if new_text.startswith("```sql"):
        new_text = new_text[len("```sql") :]
    elif new_text.startswith("```"):
        new_text = new_text[len("```") :]
    if new_text.endswith("```"):
        new_text = new_text[: -len("```")]
    return new_text.strip()


def deduplicate_documents(*documents_results: list[Document]) -> list[Document]:
    seen_doc_ids = set()
    final_documents = []
    for documents in documents_results:
        for document in documents:
            if document.id not in seen_doc_ids:
                seen_doc_ids.add(document.id)
                final_documents.append(document)
    return final_documents
