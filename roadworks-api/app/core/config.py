from pydantic import Field
from pydantic_settings import BaseSettings
from typing import List, Optional
import json


class Settings(BaseSettings):
    PROJECT_NAME: str = "Road Work Ways"
    DEBUG: bool = False

    # Database
    DATABASE_URL: str = "postgresql://postgres:password@localhost:5432/roadworks_db"

    # JWT
    SECRET_KEY: str = "change-me-in-production-use-at-least-32-characters"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 480  # 8 hours

    # CORS
    BACKEND_CORS_ORIGINS: List[str] = ["http://localhost:5173", "http://localhost:3000"]

    # AI (all optional: the application runs normally when these are unset)
    AI_PROVIDER: str = "azure_openai"
    AZURE_OPENAI_ENDPOINT: Optional[str] = None
    AZURE_OPENAI_API_KEY: Optional[str] = None
    AZURE_OPENAI_API_VERSION: str = "2024-06-01"
    AZURE_OPENAI_CHAT_DEPLOYMENT: Optional[str] = None
    AZURE_OPENAI_EMBEDDING_DEPLOYMENT: Optional[str] = None

    # Project documents. Keep DOCUMENT_STORAGE_DIR outside any web-served directory.
    DOCUMENT_STORAGE_DIR: str = "./storage/documents"
    DOCUMENT_MAX_SIZE_MB: int = Field(default=20, ge=1, le=100)

    model_config = {"env_file": ".env", "case_sensitive": True, "extra": "ignore"}

    @property
    def ai_configured(self) -> bool:
        return bool(
            self.AZURE_OPENAI_ENDPOINT
            and self.AZURE_OPENAI_API_KEY
            and self.AZURE_OPENAI_CHAT_DEPLOYMENT
            and self.AZURE_OPENAI_EMBEDDING_DEPLOYMENT
        )

    @property
    def document_max_size_bytes(self) -> int:
        return self.DOCUMENT_MAX_SIZE_MB * 1024 * 1024


settings = Settings()
