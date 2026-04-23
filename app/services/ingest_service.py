from fastapi import Depends
from app.repositories.vector_repository import get_vector_store, get_chroma_collection
from app.rag.loaders.pdf_loader import pdf_loader
from app.rag.chunks.semantic_chunk import semantic_chunker
from app.repositories.vector_repository import get_document_from_vectorstore, get_vector_store
from app.integrations.embeddings.huggingface_embeddings import get_embedding_function

def ingest_service(query: str = Depends(pdf_loader)):
    collection = get_chroma_collection()
    embedder = get_embedding_function()
    query_embedding = embedder.encode(query)[0].tolist()
    docs = pdf_loader(query)
    chunks = semantic_chunker(docs)
    for i, chunk in enumerate(chunks):
        page = chunk.metadata.get("page", "na")
        chunk.metadata["chunk_id"] = f"{query}_page_{page}_{i}"
    vector_store = get_vector_store(document=chunk, collection=collection)
    return vector_store