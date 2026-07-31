"""Recursive character text splitting that prefers paragraph/sentence boundaries."""

from __future__ import annotations

import logging

from .config import CHUNK_OVERLAP, CHUNK_SIZE

logger = logging.getLogger(__name__)

_SEPARATORS: tuple[str, ...] = ("\n\n", "\n", ".")


def recursive_split_text(
    text: str,
    chunk_size: int | None = None,
    overlap: int | None = None,
) -> list[str]:
    """
    Split text into overlapping chunks.

    Tries separators in order: paragraphs (\\n\\n), lines (\\n), then sentences (.).
    When chunk_size/overlap are omitted, values come from fail-fast config.
    """
    size = CHUNK_SIZE if chunk_size is None else chunk_size
    ov = CHUNK_OVERLAP if overlap is None else overlap

    if size < 1:
        raise ValueError(f"chunk_size must be >= 1, got {size}")
    if ov < 0:
        raise ValueError(f"overlap must be >= 0, got {ov}")
    if ov >= size:
        raise ValueError(f"overlap ({ov}) must be < chunk_size ({size})")

    cleaned = text.strip()
    if not cleaned:
        return []

    chunks = _split_recursive(cleaned, size, list(_SEPARATORS))
    merged = _merge_with_overlap(chunks, size, ov)
    logger.info(
        "Split text into %s chunks (size=%s overlap=%s chars=%s)",
        len(merged),
        size,
        ov,
        len(cleaned),
    )
    return merged


def _split_recursive(
    text: str,
    chunk_size: int,
    separators: list[str],
) -> list[str]:
    if len(text) <= chunk_size:
        return [text] if text else []

    if not separators:
        return [
            text[i : i + chunk_size]
            for i in range(0, len(text), chunk_size)
        ]

    separator = separators[0]
    rest = separators[1:]
    parts = text.split(separator) if separator else [text]

    results: list[str] = []
    buffer = ""
    for index, part in enumerate(parts):
        piece = part if index == len(parts) - 1 else f"{part}{separator}"
        if not piece:
            continue
        candidate = buffer + piece
        if len(candidate) <= chunk_size:
            buffer = candidate
            continue
        if buffer:
            results.extend(_split_recursive(buffer, chunk_size, rest))
            buffer = ""
        if len(piece) <= chunk_size:
            buffer = piece
        else:
            results.extend(_split_recursive(piece, chunk_size, rest))
            buffer = ""
    if buffer:
        results.extend(_split_recursive(buffer, chunk_size, rest))
    return results


def _merge_with_overlap(
    pieces: list[str],
    chunk_size: int,
    overlap: int,
) -> list[str]:
    if not pieces:
        return []

    chunks: list[str] = []
    current = ""
    for piece in pieces:
        if not current:
            current = piece
            continue
        candidate = current + piece
        if len(candidate) <= chunk_size:
            current = candidate
            continue
        chunks.append(current)
        if overlap > 0 and len(current) > overlap:
            current = current[-overlap:] + piece
        else:
            current = piece
        if len(current) > chunk_size:
            # Piece alone exceeded size after overlap prefix; hard-cut.
            while len(current) > chunk_size:
                chunks.append(current[:chunk_size])
                current = current[chunk_size - overlap :] if overlap else current[chunk_size:]
    if current:
        chunks.append(current)
    return [item for item in chunks if item.strip()]
