from functools import cache

from langchain_huggingface import HuggingFaceEmbeddings

from app.core.settings import settings


@cache
def get_embedding_function() -> HuggingFaceEmbeddings:
    return HuggingFaceEmbeddings(
        model_name=settings.EMBEDDING_MODEL,
        encode_kwargs={"normalize_embeddings": True},
    )
