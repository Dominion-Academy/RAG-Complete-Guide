from pathlib import Path
from uuid import uuid4

from qdrant_client import QdrantClient

from src.components.embeddings import FastEmbedEmbeddingsModel
from src.components.knowledge_storage import Document, QdrantCollectionKnowledgeStorage, SimpleRetriever
from src.components.text_splitters import recursive_split


HELPDESK_DATA_DIR: Path = Path(__file__).resolve().parents[2] / "datasets" / "ai_helpdesk" / "data"
HELPDESK_COLLECTION = "meta_architectures_helpdesk"
EMBEDDING_MODEL = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
CHUNK_SIZE = 1200


def load_helpdesk_documents() -> list[Document]:
    documents: list[Document] = []
    for path in sorted(HELPDESK_DATA_DIR.glob("*.md")):
        documents.append(
            Document(
                text=path.read_text(encoding="utf-8"),
                metadata={"source": path.name, "title": path.stem},
            )
        )
    return documents


def load_helpdesk_chunks(chunk_size: int = CHUNK_SIZE) -> list[Document]:
    documents: list[Document] = []
    for document in load_helpdesk_documents():
        for index, chunk in enumerate(recursive_split(document.text, max_chars=chunk_size)):
            chunk = chunk.strip()
            if not chunk:
                continue
            documents.append(
                Document(
                    id=uuid4(),
                    text=chunk,
                    metadata={
                        "source": document.metadata["source"],
                        "title": document.metadata["title"],
                        "chunk": index,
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
    storage.add_documents(load_helpdesk_chunks())
    return storage


def create_helpdesk_retriever() -> SimpleRetriever:
    return SimpleRetriever(create_helpdesk_storage())
