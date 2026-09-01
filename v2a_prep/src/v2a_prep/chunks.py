"""Split a WAV into overlapping time windows with timestamp offsets."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from .ffmpeg_run import run_ffmpeg, run_ffprobe


@dataclass(frozen=True)
class WavChunk:
    path: Path
    start_sec: float
    duration_sec: float


def probe_duration_sec(media_path: str | Path) -> float:
    """Return media duration in seconds via ffprobe."""
    raw = run_ffprobe(
        [
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "default=noprint_wrappers=1:nokey=1",
            str(media_path),
        ]
    ).strip()
    try:
        value = float(raw)
    except ValueError as exc:
        raise RuntimeError(f"ffprobe returned a non-numeric duration: {raw!r}") from exc
    if value <= 0:
        raise RuntimeError(f"media duration must be positive, got {value}")
    return value


def split_wav_chunks(
    wav_path: str | Path,
    *,
    work_dir: str | Path,
    chunk_sec: float,
    overlap_sec: float,
) -> list[WavChunk]:
    """
    Cut WAV into chunks of chunk_sec with overlap_sec (timestamp shift = start_sec).

    Last chunk may be shorter. overlap_sec must be < chunk_sec.
    """
    source = Path(wav_path)
    if not str(wav_path).strip():
        raise ValueError("wav_path must not be empty")
    if not str(work_dir).strip():
        raise ValueError("work_dir must not be empty")
    if not source.is_file():
        raise FileNotFoundError(f"WAV not found: {source}")
    if chunk_sec <= 0:
        raise ValueError("chunk_sec must be > 0")
    if overlap_sec < 0:
        raise ValueError("overlap_sec must be >= 0")
    if overlap_sec >= chunk_sec:
        raise ValueError("overlap_sec must be < chunk_sec")

    dest_root = Path(work_dir)
    dest_root.mkdir(parents=True, exist_ok=True)
    total = probe_duration_sec(source)
    step = chunk_sec - overlap_sec
    chunks: list[WavChunk] = []
    start = 0.0
    index = 0
    while start < total:
        duration = min(chunk_sec, total - start)
        out_path = dest_root / f"{source.stem}_chunk_{index:04d}.wav"
        run_ffmpeg(
            [
                "-hide_banner",
                "-loglevel",
                "error",
                "-y",
                "-ss",
                f"{start:.3f}",
                "-t",
                f"{duration:.3f}",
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
        )
        chunks.append(
            WavChunk(path=out_path, start_sec=start, duration_sec=duration)
        )
        index += 1
        start += step
        if duration < chunk_sec:
            break
    return chunks
