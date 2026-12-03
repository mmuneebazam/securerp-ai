"""Environment-driven configuration. No secrets are stored in source control."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent


def _bool(name: str, default: bool) -> bool:
    return os.getenv(name, str(default)).strip().lower() in {"1", "true", "yes", "on"}


def _float(name: str, default: float) -> float:
    try:
        return float(os.getenv(name, default))
    except (TypeError, ValueError):
        return default


@dataclass(frozen=True)
class Settings:
    app_mode: str = os.getenv("APP_MODE", "demo").lower()
    match_threshold: float = _float("MATCH_THRESHOLD", 0.78)
    extraction_threshold: float = _float("EXTRACTION_THRESHOLD", 0.70)
    llm_api_key: str = os.getenv("LLM_API_KEY", "")
    llm_base_url: str = os.getenv("LLM_BASE_URL", "https://api.openai.com/v1")
    llm_model: str = os.getenv("LLM_MODEL", "gpt-4o-mini")
    llm_timeout: float = _float("LLM_TIMEOUT", 45)

    odoo_url: str = os.getenv("ODOO_URL", "http://localhost:8069")
    odoo_db: str = os.getenv("ODOO_DB", "odoo")
    odoo_username: str = os.getenv("ODOO_USERNAME", "admin")
    odoo_api_key: str = os.getenv("ODOO_API_KEY", "")

    audit_log: Path = Path(os.getenv("AUDIT_LOG", str(BASE_DIR / "data" / "audit.jsonl")))
    quote_store: Path = Path(os.getenv("QUOTE_STORE", str(BASE_DIR / "data" / "quotes.json")))

    @property
    def llm_enabled(self) -> bool:
        return bool(self.llm_api_key.strip())

    @property
    def is_demo(self) -> bool:
        return self.app_mode != "odoo"


settings = Settings()
