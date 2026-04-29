import os
import unittest

os.environ.setdefault("GEMINI_API_KEY", "test")
os.environ.setdefault("EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2")
os.environ.setdefault("RERANKER_MODEL", "BAAI/bge-reranker-base")
os.environ.setdefault("CHROMA_API_KEY", "test")
os.environ.setdefault("CHROMA_TENANT", "test")
os.environ.setdefault("CHROMA_DATABASE", "test")
os.environ.setdefault("CHROMA_COLLECTION_NAME", "test_collection")

from langchain_core.documents import Document

import app.services.ingest_service as ingest_module
from app.rag.chunks.chunker import chunker
from app.utils.organizer_retrieve import organizer_retrieve


class RagUnitsTest(unittest.TestCase):
    def test_chunker_keeps_source_page_and_adds_chunk_id(self) -> None:
        chunks = chunker(
            [
                Document(
                    page_content="Texto simples para chunk.",
                    metadata={"source": "arquivo.pdf", "page": 2},
                )
            ]
        )

        self.assertEqual(len(chunks), 1)
        self.assertEqual(chunks[0].metadata["source"], "arquivo.pdf")
        self.assertEqual(chunks[0].metadata["page"], 2)
        self.assertTrue(chunks[0].metadata["chunk_id"])

    def test_organizer_retrieve_accepts_scored_documents(self) -> None:
        doc = Document(
            page_content="Contexto",
            metadata={"source": "arquivo.pdf", "chunk_id": "chunk-1"},
        )

        result = organizer_retrieve([(doc, 0.91)])

        self.assertEqual(result["context"], ["Contexto"])
        self.assertEqual(result["sources"], ["arquivo.pdf"])
        self.assertEqual(result["chunk_id"], ["chunk-1"])
        self.assertEqual(result["retrieval_score"], [0.91])

    def test_ingest_service_indexes_normalized_documents(self) -> None:
        indexed_documents = None

        def fake_normalize_pdf(file_path: str, source_name: str | None = None) -> list[Document]:
            return [
                Document(
                    page_content="Texto",
                    metadata={"source": source_name, "page": 0, "chunk_id": "chunk-1"},
                )
            ]

        def fake_get_vector_store(document: list[Document] | None = None):
            nonlocal indexed_documents
            indexed_documents = document
            return object()

        original_normalize_pdf = ingest_module.normalize_pdf
        original_get_vector_store = ingest_module.get_vector_store
        ingest_module.normalize_pdf = fake_normalize_pdf
        ingest_module.get_vector_store = fake_get_vector_store

        try:
            result = ingest_module.ingest_service("temp.pdf", source_name="arquivo.pdf")
        finally:
            ingest_module.normalize_pdf = original_normalize_pdf
            ingest_module.get_vector_store = original_get_vector_store

        self.assertEqual(result, {"document_source": "arquivo.pdf", "chunks_count": 1})
        self.assertEqual(indexed_documents[0].metadata["source"], "arquivo.pdf")


if __name__ == "__main__":
    unittest.main()
