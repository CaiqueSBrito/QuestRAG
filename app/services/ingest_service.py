from fastapi import Depends
import tiktoken
from app.repositories.vector_repository import get_vector_store, get_chroma_collection
from app.rag.loaders.pdf_loader import pdf_loader
from app.rag.chunks.chunker import chunk_sections
from app.repositories.vector_repository import get_document_from_vectorstore, get_vector_store
from app.integrations.embeddings.huggingface_embeddings import get_embedding_function

def ingest_service(file_path: str):
    docs = pdf_loader(file_path)
    chunks = chunk_sections(docs)
    vector_store = get_vector_store(document=chunks)
    return vector_store