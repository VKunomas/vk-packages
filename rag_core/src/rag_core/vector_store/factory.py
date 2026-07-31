"""Factory for vector store backends selected by VECTOR_DB_TYPE."""

from __future__ import annotations

import logging

from ..config import settings
from ..embeddings import UniversalEmbeddingFunction
from .base import BaseVectorStore
from .chroma_store import ChromaStore

logger = logging.getLogger(__name__)


def get_vector_store() -> BaseVectorStore:
    db_type = settings.VECTOR_DB_TYPE.strip().lower()
    if db_type == "chroma":
        logger.info("Creating ChromaStore")
        return ChromaStore(UniversalEmbeddingFunction())
    raise ValueError(f"Unknown VECTOR_DB_TYPE: {settings.VECTOR_DB_TYPE!r}")
