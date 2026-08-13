"""Facade: SourceCatalog defaults db_path from fail-fast VECTOR_DB_PATH."""

from __future__ import annotations

from pathlib import Path

from source_catalog import CATALOG_NAME
from source_catalog import SourceCatalog as PackageSourceCatalog

from ..config import settings


class SourceCatalog(PackageSourceCatalog):
    """Same catalog as the source_catalog package; path from settings if omitted."""

    def __init__(self, db_path: Path | None = None) -> None:
        if db_path is None:
            base = settings.resolved_vector_db_path
            base.mkdir(parents=True, exist_ok=True)
            db_path = base / CATALOG_NAME
        super().__init__(db_path)
