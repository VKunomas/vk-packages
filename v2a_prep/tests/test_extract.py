"""Validation and ffmpeg-missing path without a live binary."""

from __future__ import annotations

from pathlib import Path
from unittest.mock import patch

import pytest

from v2a_prep import extract_audio_wav, split_wav_chunks
from v2a_prep.ffmpeg_run import FfmpegError, run_ffmpeg


def test_extract_rejects_empty_source() -> None:
    with pytest.raises(ValueError, match="source_path"):
        extract_audio_wav("  ", work_dir="/tmp")


def test_extract_rejects_empty_work_dir() -> None:
    with pytest.raises(ValueError, match="work_dir"):
        extract_audio_wav("/tmp/x.mp4", work_dir=" ")


def test_extract_missing_file(tmp_path: Path) -> None:
    missing = tmp_path / "nope.mp4"
    with pytest.raises(FileNotFoundError):
        extract_audio_wav(missing, work_dir=tmp_path)


def test_split_rejects_empty_wav_path(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="wav_path"):
        split_wav_chunks("  ", work_dir=tmp_path, chunk_sec=10, overlap_sec=1)


def test_split_rejects_empty_work_dir(tmp_path: Path) -> None:
    wav = tmp_path / "a.wav"
    wav.write_bytes(b"fake")
    with pytest.raises(ValueError, match="work_dir"):
        split_wav_chunks(wav, work_dir=" ", chunk_sec=10, overlap_sec=1)


def test_split_rejects_bad_overlap(tmp_path: Path) -> None:
    wav = tmp_path / "a.wav"
    wav.write_bytes(b"fake")
    with pytest.raises(ValueError, match="overlap_sec"):
        split_wav_chunks(wav, work_dir=tmp_path, chunk_sec=10, overlap_sec=10)


def test_ffmpeg_missing_binary() -> None:
    with patch("v2a_prep.ffmpeg_run.subprocess.run", side_effect=FileNotFoundError("x")):
        with pytest.raises(FfmpegError, match="not installed"):
            run_ffmpeg(["-version"])
