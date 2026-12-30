import tempfile
import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient

from app.api.routes import chat_routes
from app.core.settings import settings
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
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.enterContext(patch.object(settings, "JOB_DB_PATH", f"{directory.name}/jobs.sqlite3"))
        self.client = self.enterContext(TestClient(app))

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

    def test_document_ingest_rejects_non_pdf(self) -> None:
        response = self.client.post(
            "/documents/ingest",
            files={"file": ("arquivo.txt", b"texto", "text/plain")},
        )

        self.assertEqual(response.status_code, 400)


if __name__ == "__main__":
    unittest.main()
