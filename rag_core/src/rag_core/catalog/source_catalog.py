"""SQLite catalog: folder/source tree next to the vector DB path."""

from __future__ import annotations

import logging
import sqlite3
import uuid
from datetime import datetime, timezone
from pathlib import Path

from ..config import settings
from ._db import CATALOG_NAME, ROOT_NAME, SCHEMA, node_from_row, source_from_row
from .models import CatalogNode, SourceRecord, TreeNode

logger = logging.getLogger(__name__)


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _new_id() -> str:
    return str(uuid.uuid4())


class SourceCatalog:
    """Hierarchical source registry (folders + documents) backed by SQLite."""

    def __init__(self, db_path: Path | None = None) -> None:
        base = settings.resolved_vector_db_path
        base.mkdir(parents=True, exist_ok=True)
        self._path = db_path if db_path is not None else base / CATALOG_NAME
        self._conn = sqlite3.connect(str(self._path))
        self._conn.row_factory = sqlite3.Row
        self._conn.execute("PRAGMA foreign_keys = ON")
        self._conn.executescript(SCHEMA)
        self._conn.commit()
        self._ensure_root()
        logger.info("SourceCatalog ready: path=%s", self._path)

    @property
    def path(self) -> Path:
        return self._path

    def close(self) -> None:
        self._conn.close()

    def root_id(self) -> str:
        row = self._conn.execute(
            "SELECT id FROM nodes WHERE parent_id IS NULL AND kind = 'folder' "
            "AND name = ? LIMIT 1",
            (ROOT_NAME,),
        ).fetchone()
        if row is None:
            raise RuntimeError("Catalog root folder is missing")
        return str(row["id"])

    def ensure_folder(self, parent_id: str, name: str) -> CatalogNode:
        name = name.strip()
        if not name:
            raise ValueError("Folder name must not be empty")
        self._require_folder(parent_id)
        existing = self._conn.execute(
            "SELECT * FROM nodes WHERE parent_id = ? AND name = ?",
            (parent_id, name),
        ).fetchone()
        if existing is not None:
            if existing["kind"] != "folder":
                raise ValueError(f"Name already used by a source: {name!r}")
            return node_from_row(existing)
        node_id = _new_id()
        created = _utc_now()
        self._conn.execute(
            "INSERT INTO nodes (id, parent_id, kind, name, created_at) "
            "VALUES (?, ?, 'folder', ?, ?)",
            (node_id, parent_id, name, created),
        )
        self._conn.commit()
        logger.info("Folder created: id=%s name=%s parent=%s", node_id, name, parent_id)
        return CatalogNode(
            id=node_id,
            parent_id=parent_id,
            kind="folder",
            name=name,
            created_at=created,
        )

    def get_source_by_hash(self, file_hash: str) -> SourceRecord | None:
        row = self._conn.execute(
            "SELECT * FROM sources WHERE file_hash = ?",
            (file_hash,),
        ).fetchone()
        if row is None:
            return None
        return source_from_row(row)

    def register_source(
        self,
        *,
        parent_id: str,
        file_hash: str,
        filename: str,
        suffix: str,
        chunks_added: int,
        active: bool = True,
    ) -> SourceRecord:
        if chunks_added < 0:
            raise ValueError("chunks_added must be >= 0")
        existing = self.get_source_by_hash(file_hash)
        if existing is not None:
            return existing
        self._require_folder(parent_id)
        display = filename.strip() or file_hash[:12]
        node_id = _new_id()
        created = _utc_now()
        self._conn.execute(
            "INSERT INTO nodes (id, parent_id, kind, name, created_at) "
            "VALUES (?, ?, 'source', ?, ?)",
            (node_id, parent_id, display, created),
        )
        self._conn.execute(
            "INSERT INTO sources "
            "(node_id, file_hash, filename, suffix, chunks_added, ingested_at, active) "
            "VALUES (?, ?, ?, ?, ?, ?, ?)",
            (
                node_id,
                file_hash,
                filename,
                suffix,
                chunks_added,
                created,
                1 if active else 0,
            ),
        )
        self._conn.commit()
        logger.info(
            "Source registered: id=%s hash=%s chunks=%s",
            node_id,
            file_hash[:12],
            chunks_added,
        )
        return SourceRecord(
            node_id=node_id,
            file_hash=file_hash,
            filename=filename,
            suffix=suffix,
            chunks_added=chunks_added,
            ingested_at=created,
            active=active,
        )

    def list_sources(self) -> list[SourceRecord]:
        rows = self._conn.execute(
            "SELECT * FROM sources ORDER BY ingested_at DESC"
        ).fetchall()
        return [source_from_row(row) for row in rows]

    def list_active_source_ids(self) -> list[str]:
        rows = self._conn.execute(
            "SELECT node_id FROM sources WHERE active = 1"
        ).fetchall()
        return [str(row["node_id"]) for row in rows]

    def set_active(self, source_id: str, active: bool) -> None:
        cur = self._conn.execute(
            "UPDATE sources SET active = ? WHERE node_id = ?",
            (1 if active else 0, source_id),
        )
        if cur.rowcount == 0:
            raise ValueError(f"Unknown source_id: {source_id}")
        self._conn.commit()

    def set_active_many(self, source_ids: list[str], active: bool) -> None:
        for source_id in source_ids:
            self.set_active(source_id, active)

    def move_node(self, node_id: str, new_parent_id: str) -> None:
        if node_id == new_parent_id:
            raise ValueError("Cannot move a node under itself")
        node = self._get_node(node_id)
        if node.parent_id is None:
            raise ValueError("Cannot move the catalog root")
        self._require_folder(new_parent_id)
        if self._is_descendant(new_parent_id, node_id):
            raise ValueError("Cannot move a folder under its descendant")
        try:
            self._conn.execute(
                "UPDATE nodes SET parent_id = ? WHERE id = ?",
                (new_parent_id, node_id),
            )
            self._conn.commit()
        except sqlite3.IntegrityError as exc:
            raise ValueError("Name conflict in destination folder") from exc

    def delete_node(self, node_id: str, *, recursive: bool = False) -> list[str]:
        """Delete a node. Returns source_ids whose Chroma chunks must be removed."""
        node = self._get_node(node_id)
        if node.parent_id is None:
            raise ValueError("Cannot delete the catalog root")
        if node.kind == "folder":
            children = self._conn.execute(
                "SELECT id FROM nodes WHERE parent_id = ?",
                (node_id,),
            ).fetchall()
            if children and not recursive:
                raise ValueError(
                    "Folder is not empty; pass recursive=True to delete cascade"
                )
            source_ids: list[str] = []
            for child in children:
                source_ids.extend(
                    self.delete_node(str(child["id"]), recursive=True)
                )
            self._conn.execute("DELETE FROM nodes WHERE id = ?", (node_id,))
            self._conn.commit()
            return source_ids
        self._conn.execute("DELETE FROM sources WHERE node_id = ?", (node_id,))
        self._conn.execute("DELETE FROM nodes WHERE id = ?", (node_id,))
        self._conn.commit()
        logger.info("Source deleted from catalog: id=%s", node_id)
        return [node_id]

    def list_tree(self, root_id: str | None = None) -> TreeNode:
        return self._build_tree(root_id or self.root_id())

    def _ensure_root(self) -> None:
        row = self._conn.execute(
            "SELECT id FROM nodes WHERE parent_id IS NULL AND name = ?",
            (ROOT_NAME,),
        ).fetchone()
        if row is not None:
            return
        self._conn.execute(
            "INSERT INTO nodes (id, parent_id, kind, name, created_at) "
            "VALUES (?, NULL, 'folder', ?, ?)",
            (_new_id(), ROOT_NAME, _utc_now()),
        )
        self._conn.commit()

    def _require_folder(self, node_id: str) -> None:
        if self._get_node(node_id).kind != "folder":
            raise ValueError(f"Parent must be a folder: {node_id}")

    def _get_node(self, node_id: str) -> CatalogNode:
        row = self._conn.execute(
            "SELECT * FROM nodes WHERE id = ?",
            (node_id,),
        ).fetchone()
        if row is None:
            raise ValueError(f"Unknown node_id: {node_id}")
        return node_from_row(row)

    def _is_descendant(self, maybe_child: str, ancestor_id: str) -> bool:
        current: str | None = maybe_child
        while current is not None:
            if current == ancestor_id:
                return True
            row = self._conn.execute(
                "SELECT parent_id FROM nodes WHERE id = ?",
                (current,),
            ).fetchone()
            if row is None:
                return False
            current = row["parent_id"]
        return False

    def _build_tree(self, node_id: str) -> TreeNode:
        node = self._get_node(node_id)
        source: SourceRecord | None = None
        if node.kind == "source":
            row = self._conn.execute(
                "SELECT * FROM sources WHERE node_id = ?",
                (node_id,),
            ).fetchone()
            if row is not None:
                source = source_from_row(row)
        child_rows = self._conn.execute(
            "SELECT id FROM nodes WHERE parent_id = ? ORDER BY kind DESC, name",
            (node_id,),
        ).fetchall()
        children = [self._build_tree(str(row["id"])) for row in child_rows]
        return TreeNode(
            id=node.id,
            parent_id=node.parent_id,
            kind=node.kind,
            name=node.name,
            created_at=node.created_at,
            source=source,
            children=children,
        )
