from pathlib import Path
from shutil import copyfileobj
from tempfile import NamedTemporaryFile
from typing import Annotated

from fastapi import APIRouter, Depends, File, HTTPException, Request, UploadFile, status

from app.core.security import current_tenant
from app.core.settings import settings
from app.schemas.document_schema import IngestJob
from app.services.job_service import QueueFull

router = APIRouter(prefix="/documents", tags=["documents"])
Tenant = Annotated[str, Depends(current_tenant)]


@router.post("/ingest", response_model=IngestJob, status_code=status.HTTP_202_ACCEPTED)
def ingest_document(request: Request, tenant: Tenant, file: UploadFile = File(...)):
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Apenas arquivos PDF sao aceitos.")
    if file.size is None or file.size > settings.MAX_UPLOAD_BYTES:
        raise HTTPException(status.HTTP_413_CONTENT_TOO_LARGE, "PDF exceeds the upload limit")
    if file.file.read(5) != b"%PDF-":
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "O arquivo nao e um PDF valido.")
    file.file.seek(0)

    filename = Path(file.filename).name
    with NamedTemporaryFile(delete=False, suffix=".pdf") as target:
        path = Path(target.name)
    try:
        with path.open("wb") as target:
            copyfileobj(file.file, target, 1024 * 1024)
        job_id = request.app.state.jobs.submit(path, filename, tenant)
    except BaseException as exc:
        path.unlink(missing_ok=True)
        if isinstance(exc, QueueFull):
            raise HTTPException(
                status.HTTP_503_SERVICE_UNAVAILABLE, "Ingestion queue is full", {"Retry-After": "5"}
            ) from None
        raise
    return IngestJob(job_id=job_id, filename=filename, status="queued")


@router.get("/jobs/{job_id}", response_model=IngestJob)
def get_ingest_job(request: Request, job_id: str, tenant: Tenant):
    job = request.app.state.jobs.get(job_id, tenant)
    if job is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Job not found")
    return job
