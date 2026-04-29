import chromadb
from chromadb import ClientAPI
from app.core.settings import settings
from chromadb.api.models.Collection import Collection

_client: ClientAPI | None = None
def get_chroma_client() -> ClientAPI:
	global _client
	if _client is None:
		_client = chromadb.CloudClient(
            api_key=settings.CHROMA_API_KEY,
            tenant=settings.CHROMA_TENANT,
            database=settings.CHROMA_DATABASE
        )
	return _client

_collection: Collection | None = None

def get_chroma_collection() -> Collection:
	global _collection
	if _collection is None:
		_collection = get_chroma_client().get_or_create_collection(
		    name=settings.CHROMA_COLLECTION_NAME,
		)
	return _collection