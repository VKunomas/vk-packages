"""Chroma embedding adapter using OpenRouter via fail-fast settings."""

from __future__ import annotations

from openrouter_llm import embed
from vector_store import CallableEmbeddingFunction

from .config import settings


class UniversalEmbeddingFunction(CallableEmbeddingFunction):
    """Embed documents via OpenRouter using the model from fail-fast settings."""

    def __init__(self) -> None:
        api_key = settings.OPENROUTER_API_KEY
        model = settings.EMBEDDING_MODEL

        def _embed(texts: list[str]) -> list[list[float]]:
            return embed(texts, api_key=api_key, model=model)

        super().__init__(_embed)
