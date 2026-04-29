from langchain_core.documents import Document


def organizer_retrieve(docs_retrieved: list[Document] | list[tuple[Document, float]]) -> dict:
    """Organizes the retrieved documents into a list of context, sources, and chunk_ids.
    
    Args:
        docs_retrieved: A list of tuples containing (document, score).
    
    Returns:
        A dictionary containing the organized data.
    """
    context = []
    sources = []
    chunk_ids = []
    scores = []

    for item in docs_retrieved:
        if isinstance(item, tuple):
            doc, score = item
        else:
            doc = item
            score = doc.metadata.get("retrieval_score", 0)

        context.append(doc.page_content)
        scores.append(float(score))
        sources.append(doc.metadata.get("source", "unknown"))
        chunk_ids.append(doc.metadata.get("chunk_id", ""))

    return {
        "context": context,
        "sources": sources,
        "chunk_id": chunk_ids,
        "retrieval_score": scores,
    }
