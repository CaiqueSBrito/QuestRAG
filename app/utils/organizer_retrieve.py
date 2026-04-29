def organizer_retrieve(docs_retrieved):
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

    for doc, score in docs_retrieved:
        context.append(doc.page_content)
        scores.append(float(score))
        
        source = doc.metadata.get("file_path", "unknown")
        sources.append(source)
        
        chunk_ids.append(doc.metadata.get("chunk_id", ""))

    return {
        "context": context,
        "sources": sources,
        "chunk_id": chunk_ids,
        "retrieval_score": scores,
    }
