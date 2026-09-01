"""Optional live ffmpeg smoke: silence WAV → extract + overlapping chunks."""

from __future__ import annotations

import shutil
from pathlib import Path

import pytest

from v2a_prep import extract_audio_wav, split_wav_chunks
from v2a_prep.ffmpeg_run import run_ffmpeg

pytestmark = pytest.mark.ffmpeg


def _have_ffmpeg() -> bool:
    return shutil.which("ffmpeg") is not None and shutil.which("ffprobe") is not None


@pytest.fixture
def silence_wav(tmp_path: Path) -> Path:
    if not _have_ffmpeg():
        pytest.skip("ffmpeg/ffprobe not on PATH")
    out = tmp_path / "silence.wav"
    run_ffmpeg(
        [
            "-hide_banner",
            "-loglevel",
            "error",
            "-y",
            "-f",
            "lavfi",
            "-i",
            "anullsrc=r=16000:cl=mono",
            "-t",
            "5",
            str(out),
        ]
    )
    return out


def test_extract_roundtrip(silence_wav: Path, tmp_path: Path) -> None:
    work = tmp_path / "out"
    wav = extract_audio_wav(silence_wav, work_dir=work)
    assert wav.is_file()
    assert wav.stat().st_size > 100


def test_split_offsets(silence_wav: Path, tmp_path: Path) -> None:
    work = tmp_path / "chunks"
    chunks = split_wav_chunks(
        silence_wav,
        work_dir=work,
        chunk_sec=2.0,
        overlap_sec=0.5,
    )
    assert len(chunks) >= 3
    assert chunks[0].start_sec == pytest.approx(0.0)
    assert chunks[1].start_sec == pytest.approx(1.5)
    for chunk in chunks:
        assert chunk.path.is_file()
        assert chunk.duration_sec > 0
