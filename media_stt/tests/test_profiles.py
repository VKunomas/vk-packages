"""Profile resolution without loading Whisper."""

from __future__ import annotations

import pytest

from media_stt.profiles import profile_names, resolve_profile
from media_stt.segments import SttSegment, segments_to_markdown


def test_known_profiles() -> None:
    names = profile_names()
    assert names == ("fast", "basic", "detailed", "robust")
    assert resolve_profile("fast").whisper_model == "small"
    assert resolve_profile("basic").whisper_model == "medium"
    assert resolve_profile("detailed").whisper_model == "large-v3"
    robust = resolve_profile("robust")
    assert robust.whisper_model == "large-v3"
    assert robust.beam_size == 5
    assert robust.vad_filter is True


def test_unknown_profile() -> None:
    with pytest.raises(ValueError, match="Unknown STT profile"):
        resolve_profile("distil-large-v3")


def test_import_profiles_without_env(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("HUGGINGFACE_TOKEN", raising=False)
    monkeypatch.delenv("HF_TOKEN", raising=False)
    resolve_profile("robust")


def test_segments_markdown() -> None:
    segments = [
        SttSegment("SPEAKER_00", 0.0, 1.0, "Hello"),
        SttSegment("SPEAKER_01", 1.0, 2.0, "World"),
    ]
    text = segments_to_markdown(segments, include_speakers=True)
    assert "SPEAKER_00" in text
    assert "Hello" in text
