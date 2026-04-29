from pathlib import Path
from tempfile import NamedTemporaryFile

from fastapi import APIRouter, File, HTTPException, UploadFile, status

from app.schemas.document_schema import DocumentIngestResponse
from app.services.ingest_service import ingest_service

router = APIRouter(prefix="/documents", tags=["documents"])


@router.post("/ingest", response_model=DocumentIngestResponse, status_code=status.HTTP_201_CREATED)
async def ingest_document(file: UploadFile = File(...)) -> DocumentIngestResponse:
    if not file.filename:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Arquivo sem nome.",
        )

    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Apenas arquivos PDF sao aceitos.",
        )

    safe_filename = Path(file.filename).name
    temp_file_path: Path | None = None

    try:
        content = await file.read()
        with NamedTemporaryFile(delete=False, suffix=f"_{safe_filename}") as temp_file:
            temp_file.write(content)
            temp_file_path = Path(temp_file.name)

        result = ingest_service(str(temp_file_path), source_name=safe_filename)
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro ao ingerir documento: {exc}",
        ) from exc
    finally:
        await file.close()
        if temp_file_path and temp_file_path.exists():
            temp_file_path.unlink()

    return DocumentIngestResponse(
        filename=safe_filename,
        document_source=result["document_source"],
        chunks_count=result["chunks_count"],
    )
