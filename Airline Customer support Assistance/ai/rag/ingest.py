
from ai.rag.document_loader import (
    load_pdf_documents,
    split_documents,
)
from ai.rag.vector import create_vector_store
from langchain_huggingface import HuggingFaceEmbeddings


def ingest_documents():
    print("Loading PDF documents...")

    documents = load_pdf_documents()
    print(f"PDF pages loaded: {len(documents)}")

    print("Splitting documents into chunks...")

    chunks = split_documents(documents)
    print(f"Total chunks created: {len(chunks)}")

    print("Loading embedding model...")

    embedding_model = HuggingFaceEmbeddings(
        model_name="sentence-transformers/all-MiniLM-L6-v2",
        model_kwargs={"device": "cpu"},
        encode_kwargs={"normalize_embeddings": True},
    )

    print("Creating vector store...")

    vector_store = create_vector_store(
        chunks=chunks,
        embedding_model=embedding_model,
    )

    print(
        f"Documents stored in ChromaDB: "
        f"{vector_store._collection.count()}"
    )

    print("Document ingestion completed successfully!")


if __name__ == "__main__":
    ingest_documents()
