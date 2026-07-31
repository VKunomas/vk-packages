"""Chunk enrichment hooks (HyDE / questions) — stub for now."""

from __future__ import annotations

import logging

logger = logging.getLogger(__name__)


def enrich_with_questions(chunk: str) -> str:
    """
    Placeholder for HyDE-style question generation via OpenRouter / LLM_MODEL.

    Currently returns the chunk unchanged.
    """
    logger.info("enrich_with_questions stub: chars=%s (no-op)", len(chunk))
    return chunk
