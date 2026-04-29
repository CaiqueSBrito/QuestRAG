from langchain_core.documents import Document
from langchain_community.document_loaders import PyPDFLoader
from app.rag.chunks.chunker import chunker

def normalize_pdf(pdf_path: str, source_name: str | None = None) -> list[Document]:
	loader = PyPDFLoader(pdf_path)
	docs = loader.load()

	if source_name:
		for doc in docs:
			doc.metadata["source"] = source_name

	return chunker(docs)
