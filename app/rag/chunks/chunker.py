import tiktoken
import hashlib
from langchain_text_splitters import SemanticChunker
from langchain_core.documents import Document
from app.integrations.embeddings.huggingface_embeddings import get_embedding_function

def chunker(docs: Document) -> list[Document]:
	"""Chunks the documents using semantic chunking."""

	MAX_TOKENS = 500
	OVERLAP_TOKENS = 50

	def _get_encoder():
		return tiktoken.get_encoding("gpt-4o-mini")

	def _count_tokens(text: str) -> int:
		encoder = _get_encoder()
		return len(encoder.encode(text))

	def _split_text(text: str, max_token: int, overlap: int) -> list[str]:
		"""Split the text into chunks of tokens using the recursive splitter"""

		encoder = _get_encoder()
		tokens = encoder.encode(text)

		chunks = []
		start = 0

		while start < len(tokens):
			end = start + max_token
			chunk_tokens = tokens[start:end]
			chunks.append(encoder.decode(chunk_tokens))
			start += max_token - overlap
		
		return chunks

	def _make_chunk_id(file_path: str, section: str, index: int, content: str = "") -> str:
		# Include content prefix to avoid collisions when file+section+index repeats
		"""
		Make a unique id for each chunk.
		"""
		raw = f"{file_path}::{section}::{index}::{content[:120]}"
		return hashlib.sha256(raw.encode()).hexdigest()[:16]

	def chunk_sections(raw_selections: list[dict]) -> list[Document]:
		chunks = []

		for raw_sel in raw_selections:
			content = raw_sel.get("page_content")
			if not content:
				continue
			
			metadata = raw_sel.get("metadata", {})
			spliter = _split_text(content, MAX_TOKENS, OVERLAP_TOKENS)
			
			for i, sp in enumerate(spliter):
				chunk_metadata = metadata.copy()
				
				file_path = metadata.get("file_path", "unknown")
				section = metadata.get("section", "unknown")
				
				chunk_metadata["chunk_id"] = _make_chunk_id(file_path, section, i, sp)
				
				chunks.append(Document(page_content=sp, metadata=chunk_metadata))
		
		return chunks

	