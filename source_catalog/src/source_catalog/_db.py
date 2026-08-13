"""SQLite schema and row mappers for SourceCatalog."""

from __future__ import annotations

import sqlite3

from .models import CatalogNode, SourceRecord

CATALOG_NAME = "catalog.sqlite"
ROOT_NAME = "Library"

SCHEMA = """
CREATE TABLE IF NOT EXISTS nodes (
    id TEXT PRIMARY KEY,
    parent_id TEXT REFERENCES nodes(id),
    kind TEXT NOT NULL CHECK (kind IN ('folder', 'source')),
    name TEXT NOT NULL,
    created_at TEXT NOT NULL,
    UNIQUE (parent_id, name)
);
CREATE TABLE IF NOT EXISTS sources (
    node_id TEXT PRIMARY KEY REFERENCES nodes(id) ON DELETE CASCADE,
    file_hash TEXT NOT NULL UNIQUE,
    filename TEXT NOT NULL,
    suffix TEXT NOT NULL,
    chunks_added INTEGER NOT NULL,
    ingested_at TEXT NOT NULL,
    active INTEGER NOT NULL DEFAULT 1 CHECK (active IN (0, 1))
);
"""


def node_from_row(row: sqlite3.Row) -> CatalogNode:
    kind = str(row["kind"])
    if kind not in ("folder", "source"):
        raise ValueError(f"Invalid node kind: {kind}")
    return CatalogNode(
        id=str(row["id"]),
        parent_id=row["parent_id"],
        kind=kind,  # type: ignore[arg-type]
        name=str(row["name"]),
        created_at=str(row["created_at"]),
    )


def source_from_row(row: sqlite3.Row) -> SourceRecord:
    return SourceRecord(
        node_id=str(row["node_id"]),
        file_hash=str(row["file_hash"]),
        filename=str(row["filename"]),
        suffix=str(row["suffix"]),
        chunks_added=int(row["chunks_added"]),
        ingested_at=str(row["ingested_at"]),
        active=bool(row["active"]),
    )
