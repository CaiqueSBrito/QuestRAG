from app.core.telemetry import span
from app.rag.chunks.chunker import chunker
from app.rag.loaders.pdf_loader import pdf_loader
from app.repositories.vector_repository import get_vector_store


def ingest_service(file_path: str, source_name: str, tenant: str) -> dict:
    with span("ingest.extract"):
        pages = pdf_loader(file_path, source_name)
    with span("ingest.chunk"):
        docs = chunker(pages)
    for doc in docs:
        doc.metadata["tenant_id"] = tenant
        doc.metadata["chunk_id"] = f"{tenant}:{doc.metadata['chunk_id']}"
    with span("ingest.index"):
        get_vector_store(document=docs)
    return {"document_source": source_name, "chunks_count": len(docs)}
