from langchain_chroma import Chroma
from langchain_core.documents import Document


def get_retriever(
    vector_store: Chroma,
    top_k: int = 5,
):
    """Create a retriever that returns the top relevant policy chunks."""

    if top_k <= 0:
        raise ValueError("top_k must be greater than zero.")

    return vector_store.as_retriever(
        search_type="similarity",
        search_kwargs={"k": top_k},
    )


def retrieve_relevant_documents(
    retriever,
    query: str,
) -> list[Document]:
    """Retrieve policy documents relevant to a customer question."""

    if not query.strip():
        raise ValueError("Query cannot be empty.")

    documents = retriever.invoke(query)

    return documents


def format_retrieved_documents(
    documents: list[Document],
) -> str:
    """Format retrieved chunks with their source and page information."""

    if not documents:
        return "No relevant policy information was found."

    formatted_context = []

    for document in documents:
        source = document.metadata.get("source_file", "Unknown source")
        page = document.metadata.get("page", "Unknown page")

        formatted_context.append(
            f"Source: {source}\n"
            f"Page: {page}\n"
            f"Content: {document.page_content}"
        )

    return "\n\n---\n\n".join(formatted_context)


if __name__ == "__main__":
    print("Retriever test started")