from collections.abc import Sequence

from sentence_transformers import CrossEncoder

from app.core.settings import settings

_cross_encoder: CrossEncoder | None = None


def get_cross_encoder_client() -> CrossEncoder:
    global _cross_encoder

    if _cross_encoder is None:
        _cross_encoder = CrossEncoder(
            model_name=settings.RERANKER_MODEL,
        )

    return _cross_encoder


def score_query_passage_pair(query: str, passage: str) -> float:
    model = get_cross_encoder_client()
    score = model.predict([(query, passage)])
    return float(score[0])


def score_query_passage_pairs(query: str, passages: Sequence[str]) -> list[float]:
    if not passages:
        return []

    model = get_cross_encoder_client()
    pairs = [(query, passage) for passage in passages]
    scores = model.predict(pairs)
    return [float(score) for score in scores]
