import os
import unittest
from pathlib import Path

os.environ.setdefault("GEMINI_API_KEY", "test")
os.environ.setdefault("EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2")
os.environ.setdefault("RERANKER_MODEL", "BAAI/bge-reranker-base")
os.environ.setdefault("CHROMA_API_KEY", "test")
os.environ.setdefault("CHROMA_TENANT", "test")
os.environ.setdefault("CHROMA_DATABASE", "test")
os.environ.setdefault("CHROMA_COLLECTION_NAME", "test_collection")

from fastapi.testclient import TestClient

from app.api.routes import chat_routes, document_routes
from app.main import app


class FakeRagApp:
    def invoke(self, state: dict) -> dict:
        return {
            **state,
            "response": "Resposta gerada",
            "context": ["Contexto recuperado"],
            "reranked_context": ["Contexto reranqueado"],
            "sources": ["arquivo.pdf"],
            "chunk_id": ["chunk-1"],
            "retrieval_attempts": 1,
            "retrieval_score": [0.9],
            "reranked_score": [0.8],
            "valid_context": True,
            "validation_confidence": 0.9,
            "validation_reason": "Contexto suficiente",
            "validation_answerability": "sufficient",
            "validation_evidence": ["Contexto recuperado"],
        }


class ApiRoutesTest(unittest.TestCase):
    def setUp(self) -> None:
        self.client = TestClient(app)

    def test_health_check(self) -> None:
        response = self.client.get("/health")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"status": "ok"})

    def test_chat_route_invokes_rag_graph(self) -> None:
        original_rag_app = chat_routes.rag_app
        chat_routes.rag_app = FakeRagApp()

        try:
            response = self.client.post(
                "/chat",
                json={"question": "Qual e o tema do documento?", "max_attempts": 2},
            )
        finally:
            chat_routes.rag_app = original_rag_app

        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertEqual(payload["response"], "Resposta gerada")
        self.assertEqual(payload["sources"], ["arquivo.pdf"])
        self.assertEqual(payload["chunk_id"], ["chunk-1"])
        self.assertEqual(payload["max_attempts"], 2)
        self.assertEqual(payload["validation_answerability"], "sufficient")

    def test_document_ingest_uses_temporary_file(self) -> None:
        captured_path = None

        def fake_ingest_service(file_path: str, source_name: str | None = None) -> dict:
            nonlocal captured_path
            captured_path = file_path
            self.assertTrue(Path(file_path).exists())
            self.assertEqual(source_name, "arquivo.pdf")
            return {"document_source": source_name, "chunks_count": 3}

        original_ingest_service = document_routes.ingest_service
        document_routes.ingest_service = fake_ingest_service

        try:
            response = self.client.post(
                "/documents/ingest",
                files={"file": ("arquivo.pdf", b"%PDF-1.4\nfake", "application/pdf")},
            )
        finally:
            document_routes.ingest_service = original_ingest_service

        self.assertEqual(response.status_code, 201)
        self.assertFalse(Path(captured_path).exists())
        self.assertEqual(
            response.json(),
            {
                "filename": "arquivo.pdf",
                "document_source": "arquivo.pdf",
                "chunks_count": 3,
                "status": "indexed",
            },
        )

    def test_document_ingest_rejects_non_pdf(self) -> None:
        response = self.client.post(
            "/documents/ingest",
            files={"file": ("arquivo.txt", b"texto", "text/plain")},
        )

        self.assertEqual(response.status_code, 400)


if __name__ == "__main__":
    unittest.main()
