from chromadb import ClientAPI
from langchain_chroma import Chroma
from langchain_core.documents import Document

from app.core.settings import settings
from app.integrations.embeddings.huggingface_embeddings import get_embedding_function
from app.integrations.vectorstores.chroma_client import get_chroma_client

CANDIDATES = 20


def get_vector_store(document: list[Document] | None = None, *, client: ClientAPI | None = None) -> Chroma:
    store = Chroma(
        client=client if client is not None else get_chroma_client(),
        collection_name=settings.CHROMA_COLLECTION_NAME,
        embedding_function=get_embedding_function(),
        collection_configuration={"hnsw": {"space": "cosine"}} if not settings.CHROMA_API_KEY or client is not None else None,
    )
    if document:
        store.add_documents(document, ids=[doc.metadata["chunk_id"] for doc in document])
    return store


def get_document_from_vectorstore(query: str, metadata_filter: dict | None = None, *, tenant: str) -> list[tuple[Document, float]]:
    tenant_filter = {"tenant_id": tenant}
    if metadata_filter:
        tenant_filter = {"$and": [tenant_filter, metadata_filter]}
    return get_vector_store().similarity_search_with_relevance_scores(query, k=CANDIDATES, filter=tenant_filter)
