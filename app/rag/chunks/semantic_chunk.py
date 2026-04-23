import tiktoken
from langchain_text_splitters import SemanticChunker
from langchain_core.documents import Document
from app.integrations.embeddings.huggingface_embeddings import get_embedding_function

def semantic_chunker(docs: Document) -> list[Document]:
	"""Chunks the documents using semantic chunking."""
    
	embeddings = get_embedding_function()
	chunker = SemanticChunker(embeddings)
	return chunker.split_documents(docs)