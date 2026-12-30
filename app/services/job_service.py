"""One ingestion worker with a bounded queue. Job state lives in SQLite; run a single API process."""

import logging
import sqlite3
import threading
import uuid
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from datetime import datetime, timezone
from pathlib import Path

from app.core.telemetry import span
from app.services.ingest_service import ingest_service

logger = logging.getLogger(__name__)


class QueueFull(Exception):
    pass


class JobService:
    def __init__(self, db_path: str, capacity: int):
        self.db_path = db_path
        self._slots = threading.BoundedSemaphore(capacity)
        self._worker = ThreadPoolExecutor(max_workers=1, thread_name_prefix="ingest")
        Path(db_path).parent.mkdir(parents=True, exist_ok=True)
        self._write(
            """CREATE TABLE IF NOT EXISTS jobs (
                id TEXT PRIMARY KEY, tenant TEXT NOT NULL, filename TEXT NOT NULL, status TEXT NOT NULL,
                chunks_count INTEGER, error_code TEXT, created_at TEXT NOT NULL)"""
        )
        # Uploads are temporary, so work cut off by a restart cannot resume.
        self._write("UPDATE jobs SET status='failed', error_code='interrupted' WHERE status IN ('queued','processing')")

    def _write(self, sql: str, values: tuple = ()) -> None:
        with closing(sqlite3.connect(self.db_path, timeout=10)) as db, db:
            db.execute(sql, values)

    def submit(self, path: Path, filename: str, tenant: str) -> str:
        """Take ownership of `path` only when this returns."""
        if not self._slots.acquire(blocking=False):
            raise QueueFull
        try:
            job_id = str(uuid.uuid4())
            created_at = datetime.now(timezone.utc).isoformat()
            self._write(
                "INSERT INTO jobs (id, tenant, filename, status, created_at) VALUES (?, ?, ?, 'queued', ?)",
                (job_id, tenant, filename, created_at),
            )
            self._worker.submit(self._run, job_id, path, filename, tenant)
        except BaseException:
            self._slots.release()
            raise
        return job_id

    def _run(self, job_id: str, path: Path, filename: str, tenant: str) -> None:
        try:
            self._write("UPDATE jobs SET status='processing' WHERE id=?", (job_id,))
            with span("ingest") as current:
                chunks = ingest_service(str(path), source_name=filename, tenant=tenant)["chunks_count"]
                current.set_attribute("ingest.chunks", chunks)
            if chunks:
                self._write("UPDATE jobs SET status='completed', chunks_count=? WHERE id=?", (chunks, job_id))
            else:
                self._write("UPDATE jobs SET status='failed', error_code='no_text' WHERE id=?", (job_id,))
        except Exception as exc:
            logger.error("Ingestion job %s failed: %s", job_id, type(exc).__name__)
            self._write("UPDATE jobs SET status='failed', error_code='ingest_failed' WHERE id=?", (job_id,))
        finally:
            path.unlink(missing_ok=True)
            self._slots.release()

    def get(self, job_id: str, tenant: str) -> dict | None:
        with closing(sqlite3.connect(self.db_path, timeout=10)) as db:
            db.row_factory = sqlite3.Row
            row = db.execute(
                "SELECT id AS job_id, filename, status, chunks_count, error_code FROM jobs WHERE id=? AND tenant=?",
                (job_id, tenant),
            ).fetchone()
        return dict(row) if row else None

    def close(self) -> None:
        self._worker.shutdown(wait=True)

