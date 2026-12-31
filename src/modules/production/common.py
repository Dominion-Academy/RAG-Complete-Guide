from pathlib import Path
from uuid import uuid4

from qdrant_client import QdrantClient

from src.components.embeddings import FastEmbedEmbeddingsModel
from src.components.knowledge_storage import Document, QdrantCollectionKnowledgeStorage, SimpleRetriever
from src.components.llm import SyncOpenAILikeLLM
from src.components.text_splitters import recursive_split
from src.settings import settings


HELPDESK_DATA_DIR: Path = Path(__file__).resolve().parents[2] / "datasets" / "ai_helpdesk" / "data"
HELPDESK_COLLECTION = "production_helpdesk"
EMBEDDING_MODEL = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
DOCUMENT_ACCESS_LEVELS: dict[str, str] = {
    "jobs.md": "hr",
    "slack.md": "support",
}


def load_helpdesk_documents(chunk_size: int = 1200) -> list[Document]:
    documents: list[Document] = []
    for path in sorted(HELPDESK_DATA_DIR.glob("*.md")):
        text = path.read_text(encoding="utf-8")
        access_level = DOCUMENT_ACCESS_LEVELS.get(path.name, "public")
        for index, chunk in enumerate(recursive_split(text, max_chars=chunk_size)):
            chunk = chunk.strip()
            if not chunk:
                continue
            documents.append(
                Document(
                    id=uuid4(),
                    text=chunk,
                    metadata={
                        "source": path.name,
                        "title": path.stem,
                        "chunk": index,
                        "access_level": access_level,
                    },
                )
            )
    return documents



def create_helpdesk_storage() -> QdrantCollectionKnowledgeStorage:
    storage = QdrantCollectionKnowledgeStorage(
        embeddings_model=FastEmbedEmbeddingsModel(model_name=EMBEDDING_MODEL),
        client=QdrantClient(url="http://localhost:6333"),
        collection_name=HELPDESK_COLLECTION,
    )
    storage.drop_collection_if_exists()
    storage.create_collection_if_not_exists()
    storage.add_documents(load_helpdesk_documents())
    return storage


def create_helpdesk_retriever() -> SimpleRetriever:
    return SimpleRetriever(create_helpdesk_storage())


def format_documents(documents: list[Document], max_chars: int | None = None) -> str:
    parts = []
    for index, document in enumerate(documents, start=1):
        title = document.metadata.get("title") or document.metadata.get("source") or f"Документ {index}"
        parts.append(f"[{index}] {title}\n{document.text}")
    text = "\n\n".join(parts)
    if max_chars is not None:
        return text[:max_chars]
    return text
