"""Import must not read .env."""

from __future__ import annotations

import os

import pytest

import media_stt


def test_import_does_not_require_env(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("HF_TOKEN", raising=False)
    monkeypatch.delenv("HUGGINGFACE_TOKEN", raising=False)
    monkeypatch.delenv("HF_PYANNOTE_TOKEN", raising=False)
    assert callable(media_stt.resolve_profile)
    assert "HF_TOKEN" not in os.environ
