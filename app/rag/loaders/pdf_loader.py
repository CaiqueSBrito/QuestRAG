from langchain_community.document_loaders import PyPDFLoader
from langchain_core.documents import Document

def pdf_loader(path: str) -> list[Document]:
	loader = PyPDFLoader(path)
	return loader.load()