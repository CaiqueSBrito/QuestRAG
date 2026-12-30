from pydantic import AliasChoices, Field, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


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

    CHROMA_PATH: str = ".chroma"
    CHROMA_COLLECTION_NAME: str = "rag_documents"
    CHROMA_API_KEY: str = Field(
        default="", repr=False, validation_alias=AliasChoices("CHROMA_API_KEY", "CHROMA_DB_KEY")
    )
    CHROMA_TENANT: str = Field(default="", validation_alias=AliasChoices("CHROMA_TENANT", "TENANT"))
    CHROMA_DATABASE: str = Field(default="", validation_alias=AliasChoices("CHROMA_DATABASE", "DATABASE"))

    @model_validator(mode="after")
    def check_cloud_config(self):
        cloud = (self.CHROMA_API_KEY, self.CHROMA_TENANT, self.CHROMA_DATABASE)
        if any(cloud) and not all(cloud):
            raise ValueError("Set all three Chroma Cloud credentials or leave all three empty for local storage.")
        return self


settings = Settings()
