from app.core.settings import settings
from langchain_chroma import Chroma
from app.integrations.embeddings.huggingface_embeddings import get_embedding_function
from app.integrations.vectorstores.chroma_client import get_chroma_client
from langchain_core.documents import Document

def get_vector_store(document: list[Document] | None = None) -> Chroma:
	vector_store = Chroma(
		client=get_chroma_client(),
		collection_name=settings.CHROMA_COLLECTION_NAME,
		embedding_function=get_embedding_function(),
	)
	
	if document:
		ids = [doc.metadata["chunk_id"] for doc in document if doc.metadata.get("chunk_id")]
		vector_store.add_documents(document, ids=ids if len(ids) == len(document) else None)
		
	return vector_store

def get_document_from_vectorstore(query: str, metadata_filter: dict | None = None) -> list[tuple[Document, float]]:
	return get_vector_store().similarity_search_with_relevance_scores(query, k=20, filter=metadata_filter)
