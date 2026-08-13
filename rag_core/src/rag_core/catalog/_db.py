"""Compatibility shim: schema helpers live in the source_catalog package."""

from source_catalog._db import (
    CATALOG_NAME,
    ROOT_NAME,
    SCHEMA,
    node_from_row,
    source_from_row,
)

__all__ = [
    "CATALOG_NAME",
    "ROOT_NAME",
    "SCHEMA",
    "node_from_row",
    "source_from_row",
]
