from typing import Literal

from pydantic import BaseModel, Field


class IngestJob(BaseModel):
    job_id: str
    filename: str = Field(..., description="Nome original do arquivo enviado")
    status: Literal["queued", "processing", "completed", "failed"]
    chunks_count: int | None = Field(default=None, description="Quantidade de chunks indexados")
    error_code: Literal["interrupted", "no_text", "ingest_failed"] | None = None
