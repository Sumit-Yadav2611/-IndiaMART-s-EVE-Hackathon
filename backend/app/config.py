"""Application configuration loaded cleanly from environment variables."""

from __future__ import annotations

from pathlib import Path
from typing import List

from pydantic_settings import BaseSettings, SettingsConfigDict


BASE_DIR = Path(__file__).resolve().parent.parent


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=str(BASE_DIR / ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "ExportSaathi AI"
    app_version: str = "1.0.0"

    # AI Mode: auto | gemini | openai | demo
    ai_provider_mode: str = "auto"
    gemini_api_key: str = ""
    gemini_model: str = "gemini-2.5-flash"
    openai_api_key: str = ""
    openai_base_url: str = "https://api.openai.com/v1"
    openai_model: str = "gpt-4o-mini"

    # Database & uploads
    database_url: str = f"sqlite:///{BASE_DIR / 'exportsaathi.db'}"
    upload_dir: str = str(BASE_DIR / "uploads")
    max_upload_size_mb: int = 10

    # Security & CORS
    cors_origins: str = "http://localhost:3000,http://127.0.0.1:3000"
    rate_limit_per_minute: int = 120

    # Optional free live exchange rate
    enable_live_exchange_rate: bool = True

    @property
    def cors_origin_list(self) -> List[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]

    @property
    def resolved_ai_mode(self) -> str:
        mode = (self.ai_provider_mode or "auto").lower().strip()
        if mode == "demo":
            return "demo"
        if mode == "gemini" and self.gemini_api_key:
            return "gemini"
        if mode == "openai" and self.openai_api_key:
            return "openai"
        if mode == "auto":
            if self.gemini_api_key:
                return "gemini"
            if self.openai_api_key:
                return "openai"
        return "demo"


settings = Settings()
Path(settings.upload_dir).mkdir(parents=True, exist_ok=True)
