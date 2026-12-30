from langchain_huggingface import HuggingFaceEmbeddings


EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"


def get_embedding_model() -> HuggingFaceEmbeddings:
    """Initialize and return the sentence-transformer embedding model."""

    return HuggingFaceEmbeddings(
        model_name=EMBEDDING_MODEL,
        model_kwargs={"device": "cpu"},
        encode_kwargs={"normalize_embeddings": True},
    )


def generate_embeddings(
    texts: list[str],
    embedding_model: HuggingFaceEmbeddings,
) -> list[list[float]]:
    """Convert a list of texts into numerical embedding vectors."""

    if not texts:
        return []

    return embedding_model.embed_documents(texts)


def generate_query_embedding(
    query: str,
    embedding_model: HuggingFaceEmbeddings,
) -> list[float]:
    """Convert a customer question into an embedding vector."""

    if not query.strip():
        raise ValueError("Query cannot be empty.")

    return embedding_model.embed_query(query)
