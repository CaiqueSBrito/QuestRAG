from langchain_huggingface import HuggingFaceEmbeddings
from app.core.settings import settings
def get_embedding_function():
    """Load the sentence-transformers embedding model once per process."""
    # log.info("models.embedding.loading", model=EMBEDDING_MODEL)
    return HuggingFaceEmbeddings(
        model_name=settings.EMBEDDING_MODEL, 
        model_kwargs={"trust_remote_code": True},
        encode_kwargs={"normalize_embeddings": True}
    )