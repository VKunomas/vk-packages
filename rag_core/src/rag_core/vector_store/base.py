"""Abstract vector store contract and shared helpers."""

from __future__ import annotations

import hashlib
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Mapping, Sequence

MetadataValue = str | int | float | bool
MetadataDict = dict[str, MetadataValue]


@dataclass(frozen=True)
class SearchHit:
    id: str
    text: str
    distance: float | None
    metadata: MetadataDict


def stable_chunk_id(chunk_text: str) -> str:
    """Deterministic short id from chunk content for idempotent re-ingest."""
    digest = hashlib.sha256(chunk_text.encode("utf-8")).hexdigest()
    return digest[:16]


def resolve_chunk_ids(
    chunks: list[str],
    ids: list[str] | None,
) -> list[str]:
    if ids is None:
        return [stable_chunk_id(chunk) for chunk in chunks]
    if len(ids) != len(chunks):
        raise ValueError(
            f"ids length ({len(ids)}) must match chunks length ({len(chunks)})"
        )
    return list(ids)


def normalize_metadata(
    raw: Mapping[str, object] | None,
) -> MetadataDict:
    if not raw:
        return {}
    result: MetadataDict = {}
    for key, value in raw.items():
        if isinstance(value, (str, int, float, bool)):
            result[str(key)] = value
    return result


class BaseVectorStore(ABC):
    @abstractmethod
    def add_chunks(
        self,
        chunks: list[str],
        *,
        ids: list[str] | None = None,
        metadatas: list[MetadataDict] | None = None,
    ) -> None:
        """Upsert text chunks; ids default to stable content hashes."""

    @abstractmethod
    def search(
        self,
        query: str,
        *,
        n_results: int,
        source_ids: Sequence[str] | None = None,
    ) -> list[SearchHit]:
        """Return ranked hits; optional filter by source_id metadata."""

    @abstractmethod
    def delete_by_source_id(self, source_id: str) -> None:
        """Delete all chunks tagged with the given source_id metadata."""
