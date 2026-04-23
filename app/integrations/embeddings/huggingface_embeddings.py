from sentence_transformers import SentenceTransformer
from app.core.settings import settings
def get_embedding_function():
    """Load the sentence-transformers embedding model once per process."""
    # log.info("models.embedding.loading", model=EMBEDDING_MODEL)
    return SentenceTransformer(model_name=settings.EMBEDDING_MODEL)

