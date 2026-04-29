from collections.abc import Sequence
from app.integrations.rerankers.cross_encoder_client import get_cross_encoder_client

def _predict_pairs(pairs: Sequence[tuple[str, str]]) -> list[float]:
    """Predicts similarity scores for query-passage pairs."""
    if not pairs:
        return []

    model = get_cross_encoder_client()
    scores = model.predict(list(pairs))
    return [float(score) for score in scores]

def score_query_passage_pair(query: str, passage: str) -> float:
    return _predict_pairs([(query, passage)])[0]

def score_query_passage_pairs(query: str, passages: Sequence[str]) -> list[float]:
    if not passages:
        return []
    pairs = [(query, passage) for passage in passages]
    return _predict_pairs(pairs)
