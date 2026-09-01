"""Token and path checks that do not load models."""

from __future__ import annotations

from pathlib import Path
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

import pytest

from media_stt.transcribe import transcribe_audio_file


def test_empty_path() -> None:
    with pytest.raises(ValueError, match="audio_path"):
        transcribe_audio_file("  ", profile="fast")


def test_missing_file(tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError):
        transcribe_audio_file(str(tmp_path / "no.wav"), profile="fast")


def test_speakers_require_token(tmp_path: Path) -> None:
    wav = tmp_path / "a.wav"
    wav.write_bytes(b"x")
    with pytest.raises(ValueError, match="hf_token"):
        transcribe_audio_file(str(wav), detect_speakers=True, hf_token="")


def test_speakers_off_allows_empty_token(tmp_path: Path) -> None:
    wav = tmp_path / "a.wav"
    wav.write_bytes(b"x")
    fake_model = MagicMock()
    fake_model.transcribe.return_value = ([], SimpleNamespace(duration=1.0))
    with (
        patch(
            "media_stt.transcribe.acquire_whisper_model",
            return_value=fake_model,
        ),
        patch("media_stt.transcribe.acquire_diarization_pipeline") as diarize,
        patch("media_stt.transcribe.release_whisper_model"),
    ):
        result = transcribe_audio_file(
            str(wav),
            profile="fast",
            detect_speakers=False,
            hf_token="",
            device="cpu",
            keep_resident=False,
        )
    diarize.assert_not_called()
    fake_model.transcribe.assert_called_once()
    assert fake_model.transcribe.call_args.kwargs["condition_on_previous_text"] is False
    assert result.detect_speakers is False
    assert result.whisper_model == "small"
