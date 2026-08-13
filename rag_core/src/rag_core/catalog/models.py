"""Compatibility shim: models live in the source_catalog package."""

from source_catalog.models import CatalogNode, NodeKind, SourceRecord, TreeNode

__all__ = [
    "CatalogNode",
    "NodeKind",
    "SourceRecord",
    "TreeNode",
]
