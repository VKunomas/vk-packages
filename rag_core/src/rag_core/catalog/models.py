"""Typed records for the source catalog hierarchy."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

NodeKind = Literal["folder", "source"]


@dataclass(frozen=True)
class CatalogNode:
    id: str
    parent_id: str | None
    kind: NodeKind
    name: str
    created_at: str


@dataclass(frozen=True)
class SourceRecord:
    node_id: str
    file_hash: str
    filename: str
    suffix: str
    chunks_added: int
    ingested_at: str
    active: bool


@dataclass(frozen=True)
class TreeNode:
    """Node plus optional source fields and nested children."""

    id: str
    parent_id: str | None
    kind: NodeKind
    name: str
    created_at: str
    source: SourceRecord | None
    children: list[TreeNode]
