"""Import must not read .env."""

from __future__ import annotations

import os

import pytest

import transcript_summary


def test_import_does_not_require_env(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("OPENROUTER_API_KEY", raising=False)
    monkeypatch.delenv("API_KEY", raising=False)
    assert callable(transcript_summary.summarize_text)
    assert callable(transcript_summary.summarize_many)
    assert "OPENROUTER_API_KEY" not in os.environ
