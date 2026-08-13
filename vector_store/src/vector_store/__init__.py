"""Vector store public exports. Embedding function must be passed in."""

from .base import BaseVectorStore, MetadataDict, SearchHit, stable_chunk_id
from .chroma_store import ChromaStore
from .embedding import CallableEmbeddingFunction, EmbedCallable
from .factory import get_vector_store

__all__ = [
    "BaseVectorStore",
    "CallableEmbeddingFunction",
    "ChromaStore",
    "EmbedCallable",
    "MetadataDict",
    "SearchHit",
    "get_vector_store",
    "stable_chunk_id",
]
