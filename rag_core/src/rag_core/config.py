"""Fail-fast settings loaded from project .env (no defaults)."""

from __future__ import annotations

import logging
import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import find_dotenv, load_dotenv

logger = logging.getLogger(__name__)


def _require(name: str) -> str:
    value = os.getenv(name)
    if value is None or not value.strip():
        raise ValueError(f"Missing required env var: {name}")
    return value.strip().strip('"').strip("'")


def _require_int(name: str) -> int:
    raw = _require(name)
    try:
        return int(raw)
    except ValueError as exc:
        raise ValueError(
            f"Invalid integer for required env var: {name}={raw!r}"
        ) from exc


@dataclass(frozen=True)
class Settings:
    VECTOR_DB_TYPE: str
    VECTOR_DB_PATH: str
    LLM_API_KEY: str
    LLM_MODEL: str
    LLM_BASE_URL: str
    EMBEDDING_MODEL: str
    CHUNK_SIZE: int
    CHUNK_OVERLAP: int
    project_root: Path

    @property
    def resolved_vector_db_path(self) -> Path:
        path = Path(self.VECTOR_DB_PATH)
        if path.is_absolute():
            return path
        return (self.project_root / path).resolve()


def load_settings() -> Settings:
    """Load .env and build Settings; raise ValueError on any missing key."""
    dotenv_path = find_dotenv(usecwd=True)
    if not dotenv_path:
        raise ValueError(
            "Missing required env file: .env (not found from current working directory)"
        )
    load_dotenv(dotenv_path)
    project_root = Path(dotenv_path).resolve().parent
    logger.info("Loaded settings from %s", dotenv_path)

    return Settings(
        VECTOR_DB_TYPE=_require("VECTOR_DB_TYPE"),
        VECTOR_DB_PATH=_require("VECTOR_DB_PATH"),
        LLM_API_KEY=_require("LLM_API_KEY"),
        LLM_MODEL=_require("LLM_MODEL"),
        LLM_BASE_URL=_require("LLM_BASE_URL"),
        EMBEDDING_MODEL=_require("EMBEDDING_MODEL"),
        CHUNK_SIZE=_require_int("CHUNK_SIZE"),
        CHUNK_OVERLAP=_require_int("CHUNK_OVERLAP"),
        project_root=project_root,
    )


settings: Settings = load_settings()

VECTOR_DB_TYPE: str = settings.VECTOR_DB_TYPE
VECTOR_DB_PATH: str = settings.VECTOR_DB_PATH
LLM_API_KEY: str = settings.LLM_API_KEY
LLM_MODEL: str = settings.LLM_MODEL
LLM_BASE_URL: str = settings.LLM_BASE_URL
EMBEDDING_MODEL: str = settings.EMBEDDING_MODEL
CHUNK_SIZE: int = settings.CHUNK_SIZE
CHUNK_OVERLAP: int = settings.CHUNK_OVERLAP
