"""Facade over text_chunking: sizes from fail-fast settings when omitted."""

from __future__ import annotations

from text_chunking import recursive_split_text as split_text

from .config import CHUNK_OVERLAP, CHUNK_SIZE


def recursive_split_text(
    text: str,
    chunk_size: int | None = None,
    overlap: int | None = None,
) -> list[str]:
    """
    Split text into overlapping chunks.

    When chunk_size/overlap are omitted, values come from fail-fast config.
    """
    size = CHUNK_SIZE if chunk_size is None else chunk_size
    ov = CHUNK_OVERLAP if overlap is None else overlap
    return split_text(text, size, ov)
