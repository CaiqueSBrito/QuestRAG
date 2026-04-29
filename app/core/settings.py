from pydantic import Field, AliasChoices
from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import Literal

class Settings(BaseSettings):
    PROJECT_NAME: str = "QuestRAG"
    PROJECT_DESCRIPTION: str = "Sistema RAG para geracao de cadernos de questoes para concursos publicos"
    PROJECT_VERSION: str = "0.0.1"

    EMBEDDING_PROVIDER: Literal["google", "huggingface"] = "huggingface"
    RERANKER_MODEL: str = Field(
        default="BAAI/bge-reranker-base",
        env="RERANKER_MODEL",
    )

    GEMINI_API_KEY: str = Field(..., env="GEMINI_API_KEY")
    GEMINI_EMBEDDING_MODEL: str = "gemini-embedding-001"
    GEMINI_EMBEDDING_DIMENSIONS: int = 768
    EMBEDDING_MODEL: str = Field(..., env="EMBEDDING_MODEL")
    
    CHROMA_API_KEY: str = Field(
        ...,
        validation_alias=AliasChoices("CHROMA_API_KEY", "CHROMA_DB_KEY"),
    )
    CHROMA_TENANT: str = Field(
        ...,
        validation_alias=AliasChoices("CHROMA_TENANT", "TENANT"),
    )
    CHROMA_DATABASE: str = Field(
        ...,
        validation_alias=AliasChoices("CHROMA_DATABASE", "DATABASE"),
    )
    CHROMA_COLLECTION_NAME: str = Field(
        default="rag_documents",
        validation_alias=AliasChoices("CHROMA_COLLECTION_NAME"),
    )
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

settings = Settings()
