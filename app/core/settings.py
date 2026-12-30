import re
from typing import Annotated

from pydantic import AliasChoices, Field, field_validator, model_validator
from pydantic_settings import BaseSettings, NoDecode, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    PROJECT_NAME: str = "QuestRAG"
    PROJECT_DESCRIPTION: str = "Sistema RAG para geracao de cadernos de questoes para concursos publicos"
    PROJECT_VERSION: str = "0.0.1"

    EMBEDDING_MODEL: str = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
    RERANKER_MODEL: str = "cross-encoder/mmarco-mMiniLMv2-L12-H384-v1"
    GEMINI_API_KEY: str = Field(default="", repr=False)
    OPENROUTER_API_KEY: str = Field(default="", repr=False)
    OPENROUTER_MODEL: str = "google/gemini-2.5-flash-lite"

    # tenant=sha256-of-key pairs separated by commas. Empty means one local tenant and no authentication.
    TENANT_API_KEYS: Annotated[dict[str, str], NoDecode] = Field(default_factory=dict, repr=False)
    MAX_UPLOAD_BYTES: int = Field(default=20 * 1024 * 1024, gt=0)
    INGEST_QUEUE_SIZE: int = Field(default=4, gt=0)
    JOB_DB_PATH: str = ".chroma/jobs.sqlite3"
    TRACE_FILE: str = ""
    TRACE_OTLP_ENDPOINT: str = ""

    CHROMA_PATH: str = ".chroma"
    CHROMA_COLLECTION_NAME: str = "rag_documents"
    CHROMA_API_KEY: str = Field(
        default="", repr=False, validation_alias=AliasChoices("CHROMA_API_KEY", "CHROMA_DB_KEY")
    )
    CHROMA_TENANT: str = Field(default="", validation_alias=AliasChoices("CHROMA_TENANT", "TENANT"))
    CHROMA_DATABASE: str = Field(default="", validation_alias=AliasChoices("CHROMA_DATABASE", "DATABASE"))

    @field_validator("TENANT_API_KEYS", mode="before")
    @classmethod
    def parse_tenants(cls, value):
        if not isinstance(value, str):
            return value
        tenants = {}
        for entry in filter(None, (part.strip() for part in value.split(","))):
            tenant, _, digest = entry.partition("=")
            if not re.fullmatch(r"[a-z0-9_-]{1,40}", tenant) or not re.fullmatch(r"[0-9a-f]{64}", digest):
                raise ValueError("TENANT_API_KEYS entries must look like name=<sha256 hex of the key>.")
            if tenant in tenants or digest in tenants.values():
                raise ValueError("TENANT_API_KEYS names and keys must be unique.")
            tenants[tenant] = digest
        return tenants

    @model_validator(mode="after")
    def check_cloud_config(self):
        cloud = (self.CHROMA_API_KEY, self.CHROMA_TENANT, self.CHROMA_DATABASE)
        if any(cloud) and not all(cloud):
            raise ValueError("Set all three Chroma Cloud credentials or leave all three empty for local storage.")
        return self


settings = Settings()
