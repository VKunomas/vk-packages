"""Whisper quality/speed profiles. No .env."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

ProfileName = Literal["fast", "basic", "detailed", "robust"]


@dataclass(frozen=True)
class SttProfile:
    name: ProfileName
    whisper_model: str
    beam_size: int
    vad_filter: bool


_PROFILES: dict[str, SttProfile] = {
    "fast": SttProfile("fast", "small", beam_size=1, vad_filter=True),
    "basic": SttProfile("basic", "medium", beam_size=1, vad_filter=True),
    "detailed": SttProfile("detailed", "large-v3", beam_size=1, vad_filter=True),
    "robust": SttProfile("robust", "large-v3", beam_size=5, vad_filter=True),
}


def resolve_profile(name: str) -> SttProfile:
    """Map a profile id to decode settings. Distil checkpoints are not allowed."""
    key = (name or "").strip().lower()
    if key not in _PROFILES:
        known = ", ".join(sorted(_PROFILES))
        raise ValueError(f"Unknown STT profile {name!r}. Use one of: {known}")
    return _PROFILES[key]


def profile_names() -> tuple[str, ...]:
    return tuple(_PROFILES)
