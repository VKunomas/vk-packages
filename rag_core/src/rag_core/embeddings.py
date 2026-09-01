"""Chroma embedding adapter using llm_services via fail-fast settings."""

from __future__ import annotations

from llm_services import embed
from vector_store import CallableEmbeddingFunction

from .config import settings


class UniversalEmbeddingFunction(CallableEmbeddingFunction):
    """Embed documents via chat-completions embeddings using settings."""

    def __init__(self) -> None:
        api_key = settings.LLM_API_KEY
        model = settings.EMBEDDING_MODEL
        base_url = settings.LLM_BASE_URL

        def _embed(texts: list[str]) -> list[list[float]]:
            return embed(texts, api_key=api_key, model=model, base_url=base_url)

        super().__init__(_embed)
