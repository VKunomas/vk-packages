"""Import must not read .env."""

from __future__ import annotations

import os

import pytest

import v2a_prep


def test_import_does_not_require_env(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("FFMPEG_PATH", raising=False)
    assert callable(v2a_prep.extract_audio_wav)
    assert "FFMPEG_PATH" not in os.environ
