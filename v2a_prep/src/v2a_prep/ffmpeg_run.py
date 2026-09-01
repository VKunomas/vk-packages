"""Run ffmpeg/ffprobe. System binaries, not pip."""

from __future__ import annotations

import logging
import subprocess

logger = logging.getLogger(__name__)


class FfmpegError(RuntimeError):
    """ffmpeg or ffprobe failed or is missing."""


def run_ffmpeg(args: list[str]) -> str:
    """Run ffmpeg with args (excluding the binary name). Return stdout."""
    return _run("ffmpeg", args)


def run_ffprobe(args: list[str]) -> str:
    """Run ffprobe with args (excluding the binary name). Return stdout."""
    return _run("ffprobe", args)


def _run(binary: str, args: list[str]) -> str:
    command = [binary, *args]
    logger.info("%s %s", binary, " ".join(args[:8]))
    try:
        completed = subprocess.run(
            command,
            check=False,
            capture_output=True,
            text=True,
        )
    except FileNotFoundError as exc:
        raise FfmpegError(
            f"{binary} is not installed (needed to extract or inspect audio)"
        ) from exc
    if completed.returncode != 0:
        err = (completed.stderr or completed.stdout or "").strip()
        raise FfmpegError(f"{binary} failed: {err[-500:]}")
    return completed.stdout or ""
