"""OpenRouter-compatible embedding function for ChromaDB."""

from __future__ import annotations

import logging
from typing import cast

from chromadb.api.types import Documents, EmbeddingFunction, Embeddings
from openai import OpenAI

from .config import settings

logger = logging.getLogger(__name__)

_OPENROUTER_BASE_URL = "https://openrouter.ai/api/v1"
# WHY: Google BatchEmbedContents accepts at most 100 requests per batch.
_EMBED_BATCH_SIZE = 100


class UniversalEmbeddingFunction(EmbeddingFunction[Documents]):
    """Embed documents via OpenRouter using the model from fail-fast settings."""

    def __init__(self) -> None:
        self._client = OpenAI(
            api_key=settings.OPENROUTER_API_KEY,
            base_url=_OPENROUTER_BASE_URL,
        )
        self._model = settings.EMBEDDING_MODEL

    def __call__(self, input: Documents) -> Embeddings:
        if not input:
            return []
        documents = list(input)
        logger.info(
            "Embedding %s documents with model=%s batch_size=%s",
            len(documents),
            self._model,
            _EMBED_BATCH_SIZE,
        )
        vectors: list[list[float]] = []
        for start in range(0, len(documents), _EMBED_BATCH_SIZE):
            batch = documents[start : start + _EMBED_BATCH_SIZE]
            vectors.extend(self._embed_batch(batch))
        return cast(Embeddings, vectors)

    def _embed_batch(self, batch: list[str]) -> list[list[float]]:
        # WHY: Google embeddings via OpenRouter reject base64; request floats.
        response = self._client.embeddings.create(
            model=self._model,
            input=batch,
            encoding_format="float",
        )
        ordered = sorted(response.data, key=lambda item: item.index)
        return [list(item.embedding) for item in ordered]
