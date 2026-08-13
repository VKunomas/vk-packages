"""Facade factory: path, embedder, and type come from fail-fast settings."""

from __future__ import annotations

from vector_store import get_vector_store as create_store
from vector_store.base import BaseVectorStore

from ..config import settings
from ..embeddings import UniversalEmbeddingFunction


def get_vector_store() -> BaseVectorStore:
    return create_store(
        persist_path=settings.resolved_vector_db_path,
        embedding_function=UniversalEmbeddingFunction(),
        store_type=settings.VECTOR_DB_TYPE,
    )
