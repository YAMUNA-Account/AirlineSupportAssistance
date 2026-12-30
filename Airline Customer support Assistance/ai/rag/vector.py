import hashlib

from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_huggingface import HuggingFaceEmbeddings

from backend.core.config import VECTORSTORE_PATH


COLLECTION_NAME = "airline_policy_documents"


def _generate_chunk_ids(chunks: list[Document]) -> list[str]:
    """Generate stable IDs to avoid duplicate chunks during re-ingestion."""

    chunk_ids = []

    for chunk in chunks:
        source = chunk.metadata.get("source_file", "")
        page = chunk.metadata.get("page", "")
        start_index = chunk.metadata.get("start_index", "")

        unique_content = (
            f"{source}|{page}|{start_index}|{chunk.page_content}"
        )

        chunk_hash = hashlib.sha256(
            unique_content.encode("utf-8")
        ).hexdigest()

        chunk_ids.append(f"chunk_{chunk_hash}")

    return chunk_ids


def create_vector_store(
    chunks: list[Document],
    embedding_model: HuggingFaceEmbeddings,
) -> Chroma:
    """Store document chunks and their embeddings in ChromaDB."""

    if not chunks:
        raise ValueError("No document chunks provided.")

    VECTORSTORE_PATH.mkdir(parents=True, exist_ok=True)

    vector_store = Chroma(
        collection_name=COLLECTION_NAME,
        embedding_function=embedding_model,
        persist_directory=str(VECTORSTORE_PATH),
    )

    chunk_ids = _generate_chunk_ids(chunks)

    vector_store.add_documents(
        documents=chunks,
        ids=chunk_ids,
    )

    return vector_store


def load_vector_store(
    embedding_model: HuggingFaceEmbeddings,
) -> Chroma:
    """Load the existing persistent ChromaDB collection."""

    if not VECTORSTORE_PATH.exists():
        raise FileNotFoundError(
            f"Vector store not found: {VECTORSTORE_PATH}"
        )

    return Chroma(
        collection_name=COLLECTION_NAME,
        embedding_function=embedding_model,
        persist_directory=str(VECTORSTORE_PATH),
    )
