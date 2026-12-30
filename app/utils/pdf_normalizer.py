from langchain_core.documents import Document

from app.rag.chunks.chunker import chunker
from app.rag.loaders.pdf_loader import pdf_loader


def normalize_pdf(pdf_path: str, source_name: str | None = None) -> list[Document]:
    return chunker(pdf_loader(pdf_path, source_name))
