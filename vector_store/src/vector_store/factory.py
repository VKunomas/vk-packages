"""Factory for vector store backends. Path, embedder, and type are injected."""

from __future__ import annotations

import logging
from pathlib import Path

from chromadb.api.types import Documents, EmbeddingFunction

from .base import BaseVectorStore
from .chroma_store import ChromaStore

logger = logging.getLogger(__name__)


def get_vector_store(
    persist_path: str | Path,
    embedding_function: EmbeddingFunction[Documents],
    store_type: str,
) -> BaseVectorStore:
    """Build a store. Does not read .env; caller supplies path, embedder, type."""
    db_type = store_type.strip().lower()
    if db_type == "chroma":
        logger.info("Creating ChromaStore")
        return ChromaStore(Path(persist_path), embedding_function)
    raise ValueError(f"Unknown VECTOR_DB_TYPE: {store_type!r}")
