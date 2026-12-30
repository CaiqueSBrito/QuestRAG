"""Measure first-stage recall, reranking and latency over several documents.

python -m evaluation.multidoc          run the models locally and rewrite multidoc_results.json
python -m evaluation.multidoc --check  recompute the published summary offline
"""

import json
import math
import platform
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

from langchain_core.documents import Document

from evaluation.corpus import documents

HERE = Path(__file__).parent
RESULTS = HERE / "multidoc_results.json"


def load_cases() -> list[dict]:
    original = json.loads((HERE / "questions.json").read_text(encoding="utf-8"))
    synthetic = json.loads((HERE / "multidoc_questions.json").read_text(encoding="utf-8"))
    return [{"source": "sample.pdf", **case} for case in original] + synthetic


def percentile(values: list[float], share: float) -> float:
    return sorted(values)[math.ceil(share * len(values)) - 1]


def summarize(rows: list[dict]) -> dict:
    groups = {
        "all": rows,
        "consumer_code": [row for row in rows if row["source"] == "sample.pdf"],
        "synthetic_regulations": [row for row in rows if row["source"] != "sample.pdf"],
    }
    summary = {}
    for name, group in groups.items():
        hits = lambda column, k: sum(row[column] is not None and row[column] <= k for row in group)
        summary[name] = {
            "questions": len(group),
            "recall_at_20": hits("vector_rank", 20),
            "vector_hits": {str(k): hits("vector_rank", k) for k in (1, 3, 5)},
            "reranked_hits": {str(k): hits("reranked_rank", k) for k in (1, 3, 5)},
        }
    summary["latency_ms"] = {
        stage: {"p50": percentile(times, 0.5), "p95": percentile(times, 0.95)}
        for stage in ("retrieve", "rerank")
        for times in [[row[f"{stage}_ms"] for row in rows]]
    }
    return summary


def run() -> dict:
    import chromadb

    from app.core.settings import settings
    from app.nodes.rerank_node import rerank_node
    from app.rag.chunks.chunker import chunker
    from app.repositories.vector_repository import CANDIDATES, get_vector_store
    from app.utils.organizer_retrieve import organizer_retrieve
    from app.utils.pdf_normalizer import normalize_pdf
    from evaluation.retrieval import PDF, gold_ids, rank

    chunks = normalize_pdf(str(PDF), PDF.name) + chunker([
        Document(page_content=text, metadata={"source": source, "page": page})
        for source, pages in documents().items()
        for page, text in enumerate(pages)
    ])
    cases = load_cases()
    labels = [
        gold_ids([chunk for chunk in chunks if chunk.metadata["source"] == case["source"]], case["page"], case["evidence"])
        for case in cases
    ]
    store = get_vector_store(chunks, client=chromadb.EphemeralClient())

    def query(question: str) -> tuple[dict, dict, float, float]:
        start = time.perf_counter()
        retrieved = organizer_retrieve(store.similarity_search_with_relevance_scores(question, k=CANDIDATES))
        middle = time.perf_counter()
        reranked = rerank_node({"question": question, **retrieved})
        end = time.perf_counter()
        return retrieved, reranked, (middle - start) * 1000, (end - middle) * 1000

    query("aquecimento")  # Load the reranker outside the timed queries.
    rows = []
    for case, relevant in zip(cases, labels, strict=True):
        retrieved, reranked, retrieve_ms, rerank_ms = query(case["question"])
        rows.append({
            "source": case["source"],
            "question": case["question"],
            "vector_rank": rank(retrieved["chunk_id"], relevant),
            # Rank over all scored candidates, before the app keeps at most eight.
            "reranked_rank": rank([item["chunk_id"] for item in reranked["scored_context"]], relevant),
            "retrieve_ms": round(retrieve_ms, 2),
            "rerank_ms": round(rerank_ms, 2),
        })
    cpu = next((line.split(":", 1)[1].strip() for line in Path("/proc/cpuinfo").read_text().splitlines() if line.startswith("model name")), "") if Path("/proc/cpuinfo").exists() else ""
    return {
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "chunks": len(chunks),
        "documents": len(documents()) + 1,
        "candidates": CANDIDATES,
        "embedding_model": settings.EMBEDDING_MODEL,
        "reranker_model": settings.RERANKER_MODEL,
        "device": f"CPU, {cpu or platform.processor()}",
        "rows": rows,
        "summary": summarize(rows),
    }


def check(results: dict) -> None:
    labels = [(case["source"], case["question"]) for case in load_cases()]
    if [(row["source"], row["question"]) for row in results["rows"]] != labels:
        raise SystemExit("Recorded rows do not match the labeled questions.")
    if results["summary"] != summarize(results["rows"]):
        raise SystemExit("Recorded summary does not match its rows.")


if __name__ == "__main__":
    if "--check" not in sys.argv:
        RESULTS.write_text(json.dumps(run(), ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    results = json.loads(RESULTS.read_text(encoding="utf-8"))
    check(results)
    print(json.dumps(results["summary"], indent=2))
