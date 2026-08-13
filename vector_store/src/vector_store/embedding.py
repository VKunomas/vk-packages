"""Chroma-compatible embedding adapter around a plain embed callable."""

from __future__ import annotations

from collections.abc import Callable
from typing import cast

from chromadb.api.types import Documents, EmbeddingFunction, Embeddings

EmbedCallable = Callable[[list[str]], list[list[float]]]


class CallableEmbeddingFunction(EmbeddingFunction[Documents]):
    """Adapt `embed(texts) -> vectors` to Chroma's EmbeddingFunction protocol."""

    def __init__(self, embed_fn: EmbedCallable) -> None:
        self._embed_fn = embed_fn

    def __call__(self, input: Documents) -> Embeddings:
        if not input:
            return []
        vectors = self._embed_fn(list(input))
        return cast(Embeddings, vectors)
