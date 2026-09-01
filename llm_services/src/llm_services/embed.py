"""Embeddings with explicit credentials and endpoint."""

from __future__ import annotations

import logging

from openai import OpenAI

from .constants import EMBED_BATCH_SIZE

logger = logging.getLogger(__name__)


def embed(
    texts: list[str],
    *,
    api_key: str,
    model: str,
    base_url: str,
) -> list[list[float]]:
    """Embed texts. Credentials are required. Empty input → []."""
    if not api_key.strip():
        raise ValueError("api_key must not be empty")
    if not model.strip():
        raise ValueError("model must not be empty")
    if not base_url.strip():
        raise ValueError("base_url must not be empty")
    if not texts:
        return []

    client = OpenAI(api_key=api_key, base_url=base_url)
    logger.info(
        "Embedding %s documents with model=%s batch_size=%s",
        len(texts),
        model,
        EMBED_BATCH_SIZE,
    )
    vectors: list[list[float]] = []
    for start in range(0, len(texts), EMBED_BATCH_SIZE):
        batch = texts[start : start + EMBED_BATCH_SIZE]
        vectors.extend(_embed_batch(client, model, batch))
    return vectors


def _embed_batch(
    client: OpenAI,
    model: str,
    batch: list[str],
) -> list[list[float]]:
    response = client.embeddings.create(
        model=model,
        input=batch,
        encoding_format="float",
    )
    ordered = sorted(response.data, key=lambda item: item.index)
    return [list(item.embedding) for item in ordered]
