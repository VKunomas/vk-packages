"""Video/audio container → mono 16 kHz WAV. ffmpeg is a system dependency."""

from .chunks import WavChunk, probe_duration_sec, split_wav_chunks
from .extract import extract_audio_wav
from .ffmpeg_run import FfmpegError

__all__ = [
    "FfmpegError",
    "WavChunk",
    "extract_audio_wav",
    "probe_duration_sec",
    "split_wav_chunks",
]
