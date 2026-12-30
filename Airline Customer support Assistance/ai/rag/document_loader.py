from pathlib import Path
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter

from backend.core.config import DOCUMENTS_PATH

def load_pdf_documents() -> list:
    DOCUMENTS_PATH.mkdir(parents=True, exist_ok=True)
    pdf_files = list(DOCUMENTS_PATH.glob("*.pdf"))
    if not pdf_files:
        raise FileNotFoundError(
            f"No PDF policy documents found in {DOCUMENTS_PATH}"
        )
    documents = []
    for pdf_file in pdf_files:
        loader = PyPDFLoader(str(pdf_file))
        loaded_pages = loader.load()

        for page in loaded_pages:
            page.metadata["source_file"] = pdf_file.name

        documents.extend(loaded_pages)
    return documents

def split_documents(
    documents: list,
    chunk_size: int = 1000,
    chunk_overlap: int = 200,
) -> list:
    """Split loaded documents into smaller overlapping chunks."""

    if chunk_size <= 0:
        raise ValueError("chunk_size must be positive.")

    if chunk_overlap < 0 or chunk_overlap >= chunk_size:
        raise ValueError(
            "chunk_overlap must be non-negative and smaller than chunk_size."
        )

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        add_start_index=True,
    )

    chunks = splitter.split_documents(documents)
#split_document here is a prebuild method in recursicesplitdocument funcito
    return chunks
