"""Extract mono 16 kHz PCM WAV into work_dir."""

from __future__ import annotations

import logging
import os
import tempfile
from pathlib import Path

from .ffmpeg_run import run_ffmpeg

logger = logging.getLogger(__name__)


def extract_audio_wav(source_path: str | Path, *, work_dir: str | Path) -> Path:
    """
    Decode any ffmpeg-readable container to mono 16 kHz PCM WAV.

    work_dir must exist or be creatable. Returns the new WAV path.
    """
    source = Path(source_path)
    if not str(source_path).strip():
        raise ValueError("source_path must not be empty")
    if not str(work_dir).strip():
        raise ValueError("work_dir must not be empty")
    if not source.is_file():
        raise FileNotFoundError(f"Media file not found: {source}")
    dest_root = Path(work_dir)
    dest_root.mkdir(parents=True, exist_ok=True)

    fd, raw_out = tempfile.mkstemp(prefix="v2a_", suffix=".wav", dir=str(dest_root))
    os.close(fd)
    out_path = Path(raw_out)
    command = [
        "-hide_banner",
        "-loglevel",
        "error",
        "-y",
        "-i",
        str(source),
        "-ac",
        "1",
        "-ar",
        "16000",
        "-c:a",
        "pcm_s16le",
        str(out_path),
    ]
    logger.info("extract wav: %s -> %s", source.name, out_path.name)
    try:
        run_ffmpeg(command)
    except Exception:
        out_path.unlink(missing_ok=True)
        raise
    return out_path
