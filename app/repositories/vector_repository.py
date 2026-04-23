from fastapi import Depends
from app.core.settings import settings
from chromadb import ClientAPI, Collection
from langchain_chroma import Chroma
from app.integrations.embeddings.huggingface_embeddings import get_embedding_function

_client: ClientAPI | None = None
_collection: Collection | None = None

def get_chroma_client() -> ClientAPI:
	global _client
	if _client is None:
		_client = chromadb.CloudClient(
            api_key=settings.CHROMA_API_KEY,
            tenant=settings.CHROMA_TENANT,
            database=settings.CHROMA_DATABASE
        )
	return _client

def get_chroma_collection(client: ClientAPI = Depends(get_chroma_client)) -> Collection:
	global _collection
	if _collection is None:
		_collection = client.get_or_create_collection(
		    name=settings.CHROMA_COLLECTION_NAME,
		)
	return _collection

def get_vector_store(document: Document, collection: Collection = Depends(get_chroma_collection)) -> Chroma:
	return Chroma(
		documents=document,
        collection=collection,
		collection_name=settings.CHROMA_COLLECTION_NAME,
	)

def get_document_from_vectorstore( query: str, vector_store: Chroma = Depends(get_vector_store)) -> Document:
	return vector_store.similarity_search(query)