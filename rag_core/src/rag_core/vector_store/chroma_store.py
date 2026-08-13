"""Compatibility shim: ChromaStore lives in the vector_store package."""

from vector_store.chroma_store import ChromaStore

__all__ = [
    "ChromaStore",
]
