"""Recursive text chunking. Callers must pass chunk_size and overlap."""

from .splitting import recursive_split_text

__all__ = [
    "recursive_split_text",
]
