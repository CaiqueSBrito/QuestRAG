from langchain_core.documents import Document
from pypdf import PdfReader


def pdf_loader(path: str, source_name: str | None = None) -> list[Document]:
    with open(path, "rb") as pdf:
        return [
            Document(page_content=page.extract_text(), metadata={"source": source_name or path, "page": index})
            for index, page in enumerate(PdfReader(pdf).pages)
        ]
