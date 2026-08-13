"""Compatibility shim: implementations live in the vector_store package."""

from vector_store.base import (
    BaseVectorStore,
    MetadataDict,
    MetadataValue,
    SearchHit,
    normalize_metadata,
    resolve_chunk_ids,
    stable_chunk_id,
)

__all__ = [
    "BaseVectorStore",
    "MetadataDict",
    "MetadataValue",
    "SearchHit",
    "normalize_metadata",
    "resolve_chunk_ids",
    "stable_chunk_id",
]
