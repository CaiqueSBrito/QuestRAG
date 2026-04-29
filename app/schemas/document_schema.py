from pydantic import BaseModel, Field


class DocumentIngestResponse(BaseModel):
    filename: str = Field(..., description="Nome original do arquivo enviado")
    document_source: str = Field(..., description="Identificador do documento salvo nos metadados do Chroma")
    chunks_count: int = Field(..., ge=0, description="Quantidade de chunks indexados")
    status: str = Field(default="indexed", description="Status da ingestao")
