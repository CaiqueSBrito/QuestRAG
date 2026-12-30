import hashlib
import sqlite3
import tempfile
import threading
import time
import unittest
from contextlib import closing
from pathlib import Path
from unittest.mock import patch

import chromadb
from fastapi.testclient import TestClient
from langchain_core.documents import Document
from langchain_core.embeddings import DeterministicFakeEmbedding
from pydantic import ValidationError

from app.api.routes import chat_routes
from app.core.settings import Settings, settings
from app.main import app
from app.nodes.retrieve_node import retrieve_node
from app.repositories import vector_repository
from app.services import job_service

PDF = b"%PDF-1.4\ncontent"


class IngestJobsTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.db_path = f"{directory.name}/jobs.sqlite3"
        for name, value in {
            "JOB_DB_PATH": self.db_path,
            "INGEST_QUEUE_SIZE": 1,
            "MAX_UPLOAD_BYTES": 1024,
            "TENANT_API_KEYS": {name: hashlib.sha256(name.encode()).hexdigest() for name in ("ana", "bia")},
        }.items():
            self.enterContext(patch.object(settings, name, value))
        self.client = self.enterContext(TestClient(app, raise_server_exceptions=False))

    def upload(self, content=PDF, key="ana", name="study.pdf"):
        return self.client.post(
            "/documents/ingest",
            files={"file": (name, content, "application/pdf")},
            headers={"Authorization": f"Bearer {key}"},
        )

    def job(self, job_id, key="ana"):
        return self.client.get(f"/documents/jobs/{job_id}", headers={"Authorization": f"Bearer {key}"})

    def finish(self, job_id):
        deadline = time.monotonic() + 5
        while (job := self.job(job_id).json())["status"] in ("queued", "processing"):
            self.assertLess(time.monotonic(), deadline)
            time.sleep(0.01)
        return job

    def test_upload_becomes_a_completed_job_visible_only_to_its_tenant(self):
        seen = {}

        def ingest(path, source_name, tenant):
            seen.update(path=Path(path), content=Path(path).read_bytes(), source=source_name, tenant=tenant)
            return {"chunks_count": 3}

        with patch.object(job_service, "ingest_service", ingest):
            response = self.upload()
            self.assertEqual(response.status_code, 202)
            job_id = response.json()["job_id"]
            job = self.finish(job_id)
        self.assertEqual((job["status"], job["chunks_count"]), ("completed", 3))
        self.assertEqual((seen["content"], seen["source"], seen["tenant"]), (PDF, "study.pdf", "ana"))
        self.assertFalse(seen["path"].exists())
        self.assertEqual(self.job(job_id, "bia").status_code, 404)

    def test_failed_and_empty_documents_report_a_code_without_internal_text(self):
        with patch.object(job_service, "ingest_service", side_effect=RuntimeError("private passage")):
            with self.assertLogs(job_service.logger) as logs:
                job = self.finish(self.upload().json()["job_id"])
        self.assertEqual(job["error_code"], "ingest_failed")
        self.assertNotIn("private", str(job) + str(logs.output))
        with patch.object(job_service, "ingest_service", return_value={"chunks_count": 0}):
            self.assertEqual(self.finish(self.upload().json()["job_id"])["error_code"], "no_text")

    def test_full_queue_rejects_work_then_recovers(self):
        release = threading.Event()

        def slow(*args, **kwargs):
            release.wait(5)
            return {"chunks_count": 1}

        with patch.object(job_service, "ingest_service", slow):
            first = self.upload().json()["job_id"]
            rejected = self.upload()
            release.set()
            self.assertEqual(rejected.status_code, 503)
            self.finish(first)
            deadline = time.monotonic() + 5
            while (retry := self.upload()).status_code == 503 and time.monotonic() < deadline:
                time.sleep(0.01)
            self.assertEqual(retry.status_code, 202)
            self.finish(retry.json()["job_id"])

    def test_restart_marks_unfinished_jobs_as_interrupted(self):
        with closing(sqlite3.connect(self.db_path)) as db, db:
            db.execute("INSERT INTO jobs VALUES ('old', 'ana', 'a.pdf', 'processing', NULL, NULL, '2026-01-01')")
        restarted = job_service.JobService(self.db_path, 1)
        self.addCleanup(restarted.close)
        self.assertEqual(restarted.get("old", "ana")["error_code"], "interrupted")

    def test_invalid_uploads_are_rejected(self):
        self.assertEqual(self.upload(b"not a pdf").status_code, 400)
        self.assertEqual(self.upload(PDF + b"x" * 1024).status_code, 413)
        self.assertEqual(self.upload(key="unknown").status_code, 401)
        self.assertEqual(self.client.get("/documents/jobs/any").status_code, 401)

    def test_oversized_stream_without_content_length_stops_early(self):
        sent = 0

        def body():
            nonlocal sent
            yield b'--b\r\nContent-Disposition: form-data; name="file"; filename="a.pdf"\r\n\r\n%PDF-'
            while sent < 200:
                sent += 1
                yield b"x" * 64 * 1024

        # TestClient buffers streams, so drive the ASGI app directly.
        import anyio

        async def run():
            chunks, status = body(), []

            async def receive():
                return {"type": "http.request", "body": next(chunks), "more_body": True}

            async def send(message):
                if message["type"] == "http.response.start":
                    status.append(message["status"])

            headers = [(b"content-type", b"multipart/form-data; boundary=b"), (b"authorization", b"Bearer ana")]
            scope = {
                "type": "http", "method": "POST", "path": "/documents/ingest", "raw_path": b"/documents/ingest",
                "query_string": b"", "headers": headers, "app": app, "root_path": "", "scheme": "http",
                "http_version": "1.1", "server": ("test", 80), "client": ("test", 1), "state": {},
            }
            await app(scope, receive, send)
            return status

        self.assertEqual(anyio.run(run), [413])
        self.assertLess(sent, 5)

    def test_chat_errors_do_not_expose_exception_text(self):
        with patch.object(chat_routes, "rag_app") as graph, self.assertLogs(chat_routes.logger) as logs:
            graph.invoke.side_effect = RuntimeError("private passage")
            response = self.client.post("/chat", json={"question": "x"}, headers={"Authorization": "Bearer ana"})
        self.assertEqual(response.status_code, 500)
        self.assertNotIn("private", response.text + str(logs.output))


class TenantTest(unittest.TestCase):
    def test_retrieval_and_retries_stay_inside_the_tenant(self):
        client = chromadb.EphemeralClient()
        embedding = DeterministicFakeEmbedding(size=8)
        with (
            patch.object(vector_repository, "get_chroma_client", return_value=client),
            patch.object(vector_repository, "get_embedding_function", return_value=embedding),
            patch.object(settings, "CHROMA_COLLECTION_NAME", "tenant_test"),
        ):
            vector_repository.get_vector_store([
                Document(page_content=text, metadata={"source": "a.pdf", "tenant_id": tenant, "chunk_id": f"{tenant}:{i}"})
                for tenant in ("ana", "bia")
                for i, text in enumerate(("same passage", "other passage"))
            ])
            state = retrieve_node({"question": "same passage", "tenant_id": "ana"})
            self.assertEqual(set(state["chunk_id"]), {"ana:0", "ana:1"})
            state["context_excluded"] = [{"chunk_id": "ana:0"}]
            self.assertEqual(retrieve_node(state)["chunk_id"], ["ana:1"])

    def test_malformed_tenant_configuration_stops_startup(self):
        digest = "a" * 64
        self.assertEqual(Settings(TENANT_API_KEYS=f"ana={digest}").TENANT_API_KEYS, {"ana": digest})
        for value in ("ana=plain-key", "ana", f"ana={digest},bia={digest}", f"=x{digest}"):
            with self.assertRaises(ValidationError):
                Settings(TENANT_API_KEYS=value)
