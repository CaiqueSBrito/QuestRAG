from pydantic import BaseModel, Field
from typing import List, Optional

class ChatMessage(BaseModel):
    text: str = Field(..., description="Texto da mensagem")

class ChatResponse(BaseModel):
    question: str = Field(..., description="Pergunta feita")
    context: List[str] = Field(..., description="Contexto da pergunta")
    sources: List[str] = Field(..., description="Fontes da pergunta")
    retrieval_attempts: int = Field(..., description="Número de tentativas de recuperação")
    max_attempts: int = Field(..., description="Número máximo de tentativas")
    response: str = Field(..., description="Resposta gerada")
    chunk_id: List[str] = Field(..., description="ID do chunk")
    metadata: List[dict] = Field(..., description="Metadados do chunk")