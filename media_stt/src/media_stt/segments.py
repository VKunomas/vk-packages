"""Transcript segment helpers for STT output."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class SttSegment:
    speaker: str
    start: float
    end: float
    text: str


def format_ts(seconds: float) -> str:
    total = max(0, int(seconds))
    hours, rem = divmod(total, 3600)
    minutes, secs = divmod(rem, 60)
    if hours:
        return f"{hours:02d}:{minutes:02d}:{secs:02d}"
    return f"{minutes:02d}:{secs:02d}"


def segments_to_markdown(
    segments: list[SttSegment],
    *,
    include_speakers: bool = False,
    include_timestamps: bool = False,
) -> str:
    """Deterministic transcript body (optional roles + timecodes)."""
    if not segments:
        return ""
    lines: list[str] = []
    for segment in segments:
        text = segment.text.strip()
        if not text:
            continue
        stamp = format_ts(segment.start)
        if include_timestamps and include_speakers:
            lines.append(f"**[{stamp}] {segment.speaker}:** {text}")
        elif include_timestamps:
            lines.append(f"**[{stamp}]:** {text}")
        elif include_speakers:
            lines.append(f"**{segment.speaker}:** {text}")
        else:
            lines.append(text)
    return "\n\n".join(lines)


def assign_speakers(
    whisper_segments: list[dict[str, float | str]],
    diarization: object,
) -> list[SttSegment]:
    """Map ASR segments to diarization speaker labels by midpoint overlap."""
    turns: list[tuple[float, float, str]] = []
    for turn, _, speaker in diarization.itertracks(yield_label=True):
        turns.append((float(turn.start), float(turn.end), str(speaker)))

    result: list[SttSegment] = []
    for item in whisper_segments:
        start = float(item["start"])
        end = float(item["end"])
        text = str(item["text"]).strip()
        if not text:
            continue
        mid = (start + end) / 2.0
        speaker = "SPEAKER_00"
        for turn_start, turn_end, label in turns:
            if turn_start <= mid <= turn_end:
                speaker = label
                break
        result.append(
            SttSegment(speaker=speaker, start=start, end=end, text=text)
        )
    return result


def segments_without_speakers(
    whisper_segments: list[dict[str, float | str]],
) -> list[SttSegment]:
    result: list[SttSegment] = []
    for item in whisper_segments:
        text = str(item["text"]).strip()
        if not text:
            continue
        result.append(
            SttSegment(
                speaker="SPEAKER_00",
                start=float(item["start"]),
                end=float(item["end"]),
                text=text,
            )
        )
    return result
