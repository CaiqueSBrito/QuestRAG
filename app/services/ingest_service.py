from app.repositories.vector_repository import get_vector_store
from app.utils.pdf_normalizer import normalize_pdf

def ingest_service(file_path: str, source_name: str | None = None) -> dict:
    docs = normalize_pdf(file_path, source_name=source_name)
    get_vector_store(document=docs)

    return {
        "document_source": source_name or file_path,
        "chunks_count": len(docs),
    }
