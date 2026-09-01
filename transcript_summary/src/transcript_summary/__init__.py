"""Summarize one or many cleaned transcripts. Credentials and optional chat= are call arguments."""

from .summarize import (
    bundled_grand_prompt,
    bundled_prompt,
    summarize_many,
    summarize_text,
)

__all__ = [
    "bundled_grand_prompt",
    "bundled_prompt",
    "summarize_many",
    "summarize_text",
]
