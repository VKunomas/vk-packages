"""Recursive character text splitting that prefers paragraph/sentence boundaries."""

from __future__ import annotations

import logging

logger = logging.getLogger(__name__)

_SEPARATORS: tuple[str, ...] = ("\n\n", "\n", ".")


def recursive_split_text(text: str, chunk_size: int, overlap: int) -> list[str]:
    """
    Split text into overlapping chunks.

    Tries separators in order: paragraphs (\\n\\n), lines (\\n), then sentences (.).
    chunk_size and overlap are required; the caller supplies values (env, UI, ingest).
    """
    if chunk_size < 1:
        raise ValueError(f"chunk_size must be >= 1, got {chunk_size}")
    if overlap < 0:
        raise ValueError(f"overlap must be >= 0, got {overlap}")
    if overlap >= chunk_size:
        raise ValueError(
            f"overlap ({overlap}) must be < chunk_size ({chunk_size})"
        )

    cleaned = text.strip()
    if not cleaned:
        return []

    chunks = _split_recursive(cleaned, chunk_size, list(_SEPARATORS))
    merged = _merge_with_overlap(chunks, chunk_size, overlap)
    logger.info(
        "Split text into %s chunks (size=%s overlap=%s chars=%s)",
        len(merged),
        chunk_size,
        overlap,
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
                current = (
                    current[chunk_size - overlap :]
                    if overlap
                    else current[chunk_size:]
                )
    if current:
        chunks.append(current)
    return [item for item in chunks if item.strip()]
