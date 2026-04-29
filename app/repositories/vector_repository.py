from fastapi import Depends
from app.core.settings import settings
from chromadb import ClientAPI, Collection
from langchain_chroma import Chroma
from app.integrations.embeddings.huggingface_embeddings import get_embedding_function
from app.integrations.vectorstores.chroma_client import get_chroma_collection
from langchain_core.documents import Document

def get_vector_store(document: list | None = None) -> Chroma:
	vector_store = Chroma(
		collection=get_chroma_collection(),
		collection_name=settings.CHROMA_COLLECTION_NAME,
		embedding_function=get_embedding_function(),
	)
	
	if document:
		vector_store.add_documents(document)
		
	return vector_store

def get_document_from_vectorstore(query: str, metadata_filter: dict | None = None) -> list[tuple[Document, float]]:
	return get_vector_store().similarity_search_with_relevance_scores(query, k=20, score_threshold=0.7, filter=metadata_filter)
