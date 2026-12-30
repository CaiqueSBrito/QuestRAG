from functools import cache

from sentence_transformers import CrossEncoder

from app.core.settings import settings


@cache
def get_cross_encoder_client() -> CrossEncoder:
    return CrossEncoder(settings.RERANKER_MODEL)
