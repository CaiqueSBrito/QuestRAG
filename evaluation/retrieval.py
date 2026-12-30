"""Run with python -m evaluation.retrieval. Never index the sample in the user's collection."""

import json
from pathlib import Path

import chromadb
from langchain_core.documents import Document

from app.core.settings import settings
from app.nodes.rerank_node import rerank_node
from app.repositories.vector_repository import CANDIDATES, get_vector_store
from app.utils.organizer_retrieve import organizer_retrieve
from app.utils.pdf_normalizer import normalize_pdf

HERE = Path(__file__).parent
PDF = HERE / "sample.pdf"


def normalize(text: str) -> str:
    return " ".join(text.casefold().split())


def gold_ids(chunks: list[Document], page: int, evidence: str) -> set[str]:
    span = normalize(evidence)
    matches = {
        chunk.metadata["chunk_id"]
        for chunk in chunks
        if chunk.metadata["page"] + 1 == page and span and span in normalize(chunk.page_content)
    }
    if not matches:
        raise ValueError(f"No chunk contains the labeled evidence on page {page}: {evidence!r}")
    return matches


def rank(ids: list[str], relevant: set[str]) -> int | None:
    return next((i for i, chunk_id in enumerate(ids, 1) if chunk_id in relevant), None)


def main() -> None:
    cases = json.loads((HERE / "questions.json").read_text(encoding="utf-8"))
    chunks = normalize_pdf(str(PDF), PDF.name)
    labels = [gold_ids(chunks, case["page"], case["evidence"]) for case in cases]
    store = get_vector_store(chunks, client=chromadb.EphemeralClient())
    print(f"{PDF.name}: {len(chunks)} chunks, {len(cases)} queries, {CANDIDATES} candidates")
    print(f"Embeddings: {settings.EMBEDDING_MODEL}\nCross-encoder: {settings.RERANKER_MODEL}")
    print(" ID   raw  reranked   question (— = miss)")
    ranks = []
    for i, (case, relevant) in enumerate(zip(cases, labels, strict=True), 1):
        question = case["question"]
        candidates = store.similarity_search_with_relevance_scores(question, k=CANDIDATES)
        state = organizer_retrieve(candidates)
        before = rank(state["chunk_id"], relevant)
        reranked = rerank_node({"question": question, **state})
        after = rank(reranked["chunk_id"], relevant)
        ranks.append((before, after))
        print(f"{i:3} {before or '—':5} {after or '—':9}   {question}")

    for k in (1, 3, 5):
        raw, reranked = [sum(r is not None and r <= k for r in column) for column in zip(*ranks)]
        print(f"Hit@{k}: {raw}/{len(cases)} -> {reranked}/{len(cases)} ({100 * (reranked - raw) / len(cases):+.1f} pp)")


if __name__ == "__main__":
    main()
