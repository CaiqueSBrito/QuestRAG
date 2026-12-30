from functools import cache

import chromadb
from chromadb import ClientAPI

from app.core.settings import settings


@cache
def get_chroma_client() -> ClientAPI:
    if not settings.CHROMA_API_KEY:
        return chromadb.PersistentClient(path=settings.CHROMA_PATH)
    return chromadb.CloudClient(
        api_key=settings.CHROMA_API_KEY,
        tenant=settings.CHROMA_TENANT,
        database=settings.CHROMA_DATABASE,
    )
