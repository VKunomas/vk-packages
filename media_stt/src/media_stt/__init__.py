"""Local speech-to-text. Import profiles without loading torch/Whisper."""

from .profiles import SttProfile, profile_names, resolve_profile
from .segments import SttSegment, format_ts, segments_to_markdown

__all__ = [
    "SttProfile",
    "SttResult",
    "SttSegment",
    "format_ts",
    "profile_names",
    "resolve_profile",
    "segments_to_markdown",
    "transcribe_audio_file",
]


def __getattr__(name: str) -> object:
    if name in {"transcribe_audio_file", "SttResult"}:
        from .transcribe import SttResult, transcribe_audio_file

        if name == "SttResult":
            return SttResult
        return transcribe_audio_file
    raise AttributeError(name)
