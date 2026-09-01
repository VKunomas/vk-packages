"""Paragraph-then-sentence split with source overlap. No .env."""

from __future__ import annotations

import re
from dataclasses import dataclass

_PARAGRAPH_SPLIT = re.compile(r"\n\s*\n")
_SENTENCE_SPLIT = re.compile(r"(?<=[.!?…])\s+")

DEFAULT_CHUNK_SIZE = 10_000
DEFAULT_OVERLAP_SIZE = 400


@dataclass(frozen=True)
class TextChunk:
    index: int
    text: str
    previous_context: str


def split_into_chunks(
    text: str,
    *,
    chunk_size: int = DEFAULT_CHUNK_SIZE,
    overlap_size: int = DEFAULT_OVERLAP_SIZE,
) -> list[TextChunk]:
    """Split text into ordered chunks. previous_context is from the source, not LLM output."""
    if chunk_size < 1:
        raise ValueError("chunk_size must be >= 1")
    if overlap_size < 0:
        raise ValueError("overlap_size must be >= 0")
    if overlap_size >= chunk_size:
        raise ValueError("overlap_size must be < chunk_size")
    if not text:
        return []
    if len(text) <= chunk_size:
        return [TextChunk(index=0, text=text, previous_context="")]

    units = _atomic_units(text, chunk_size)
    packed = _pack_units(text, units, chunk_size)
    return [
        TextChunk(
            index=index,
            text=body,
            previous_context=_previous_context(text, start, overlap_size, index),
        )
        for index, (start, body) in enumerate(packed)
    ]


def _previous_context(
    source: str,
    start: int,
    overlap: int,
    index: int,
) -> str:
    if index == 0 or overlap == 0 or start <= 0:
        return ""
    return source[max(0, start - overlap) : start]


def _atomic_units(text: str, chunk_size: int) -> list[tuple[int, int]]:
    units: list[tuple[int, int]] = []
    for start, end in _paragraph_ranges(text):
        if end - start <= chunk_size:
            units.append((start, end))
            continue
        units.extend(_sentence_units(text, start, end, chunk_size))
    return units


def _paragraph_ranges(text: str) -> list[tuple[int, int]]:
    ranges: list[tuple[int, int]] = []
    cursor = 0
    for match in _PARAGRAPH_SPLIT.finditer(text):
        if match.start() > cursor:
            ranges.append((cursor, match.start()))
        cursor = match.end()
    if cursor < len(text):
        ranges.append((cursor, len(text)))
    if not ranges and text:
        ranges.append((0, len(text)))
    return ranges


def _sentence_units(
    text: str,
    start: int,
    end: int,
    chunk_size: int,
) -> list[tuple[int, int]]:
    block = text[start:end]
    pieces: list[tuple[int, int]] = []
    cursor = 0
    for match in _SENTENCE_SPLIT.finditer(block):
        if match.start() > cursor:
            pieces.append((start + cursor, start + match.start()))
        cursor = match.end()
    if cursor < len(block):
        pieces.append((start + cursor, start + len(block)))
    if not pieces:
        pieces.append((start, end))

    units: list[tuple[int, int]] = []
    for piece_start, piece_end in pieces:
        if piece_end - piece_start <= chunk_size:
            units.append((piece_start, piece_end))
            continue
        units.extend(
            (offset, min(offset + chunk_size, piece_end))
            for offset in range(piece_start, piece_end, chunk_size)
        )
    return units


def _pack_units(
    source: str,
    units: list[tuple[int, int]],
    chunk_size: int,
) -> list[tuple[int, str]]:
    if not units:
        return [(0, source)]
    packed: list[tuple[int, str]] = []
    index = 0
    while index < len(units):
        chunk_start = units[index][0]
        chunk_end = units[index][1]
        next_index = index + 1
        while next_index < len(units):
            candidate_end = units[next_index][1]
            if candidate_end - chunk_start > chunk_size:
                break
            chunk_end = candidate_end
            next_index += 1
        packed.append((chunk_start, source[chunk_start:chunk_end]))
        index = next_index
    return packed
