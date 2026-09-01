"""Local Faster-Whisper transcription. No .env. Prefer WAV from v2a_prep."""

from __future__ import annotations

import logging
import threading
import time
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

from .gpu import (
    acquire_diarization_pipeline,
    acquire_whisper_model,
    diarization_pipeline_id,
    release_diarization_pipeline,
    release_whisper_model,
)
from .profiles import resolve_profile
from .segments import (
    SttSegment,
    assign_speakers,
    segments_without_speakers,
)

logger = logging.getLogger(__name__)

_ProgressCallback = Callable[[str, float], None]
_DIARIZE_HEARTBEAT_SEC = 2.0
_DIARIZE_SOFT_CAP = 0.9
_DIARIZE_SOFT_HORIZON_SEC = 180.0
_TRANSCRIBE_HEARTBEAT_SEC = 1.2
_TRANSCRIBE_WARMUP_CAP = 0.08
_TRANSCRIBE_WARMUP_HORIZON_SEC = 40.0


@dataclass(frozen=True)
class SttResult:
    segments: list[SttSegment]
    whisper_model: str
    diarization_model: str | None
    duration_sec: float
    detect_speakers: bool
    profile: str

    @property
    def speaker_count(self) -> int:
        return len({segment.speaker for segment in self.segments})


def _emit_progress(
    callback: _ProgressCallback | None,
    phase: str,
    fraction: float,
) -> None:
    if callback is None:
        return
    safe = min(1.0, max(0.0, float(fraction)))
    try:
        callback(phase, safe)
    except Exception:
        logger.exception("STT progress callback failed (phase=%s)", phase)


def _resolve_device(device: str | None) -> str:
    if device:
        normalized = device.strip().lower()
        if normalized in {"cuda", "cpu"}:
            return normalized
        if normalized not in {"", "auto"}:
            raise ValueError("device must be cuda, cpu, or auto")
    try:
        import torch

        return "cuda" if torch.cuda.is_available() else "cpu"
    except Exception:
        return "cpu"


def transcribe_audio_file(
    audio_path: str,
    *,
    profile: str = "robust",
    language: str | None = None,
    detect_speakers: bool = False,
    hf_token: str = "",
    device: str | None = None,
    keep_resident: bool = True,
    min_speakers: int = 1,
    max_speakers: int = 5,
    progress_callback: _ProgressCallback | None = None,
) -> SttResult:
    """
    Diarize (optional) then Faster-Whisper. Blocking; call via to_thread in async apps.

    Expect a WAV from v2a_prep (mono 16 kHz). keep_resident leaves Whisper loaded
    for the next file on an STT-only worker.
    """
    path = Path(audio_path)
    if not str(audio_path).strip():
        raise ValueError("audio_path must not be empty")
    if not path.is_file():
        raise FileNotFoundError(f"Audio file not found: {audio_path}")
    if detect_speakers and not hf_token.strip():
        raise ValueError("hf_token is required when detect_speakers is True")

    settings = resolve_profile(profile)
    resolved_device = _resolve_device(device)
    lang = (language or "").strip().lower() or None
    min_spk = max(1, int(min_speakers))
    max_spk = max(min_spk, int(max_speakers))
    wall_t0 = time.monotonic()

    logger.info(
        "STT start: file=%s device=%s whisper=%s profile=%s speakers=%s lang=%s",
        path.name,
        resolved_device,
        settings.whisper_model,
        settings.name,
        detect_speakers,
        lang or "auto",
    )

    _emit_progress(progress_callback, "convert", 1.0)

    diarization = None
    diarization_model: str | None = None
    stop_diarize_hb = threading.Event()
    duration_hint = 0.0
    raw_segments: list[dict[str, float | str]] = []

    try:
        if detect_speakers:

            def _diarize_heartbeat() -> None:
                started = time.monotonic()
                while not stop_diarize_hb.wait(_DIARIZE_HEARTBEAT_SEC):
                    elapsed = time.monotonic() - started
                    soft = min(
                        _DIARIZE_SOFT_CAP,
                        elapsed / _DIARIZE_SOFT_HORIZON_SEC,
                    )
                    _emit_progress(progress_callback, "diarize", soft)

            _emit_progress(progress_callback, "diarize", 0.0)
            hb = threading.Thread(
                target=_diarize_heartbeat,
                name="stt-diarize-hb",
                daemon=True,
            )
            hb.start()
            try:
                pipeline = acquire_diarization_pipeline(
                    hf_token=hf_token.strip(),
                    device=resolved_device,
                )
                try:
                    diarization = pipeline(
                        str(path),
                        min_speakers=min_spk,
                        max_speakers=max_spk,
                    )
                    diarization_model = diarization_pipeline_id()
                finally:
                    del pipeline
                    release_diarization_pipeline()
            finally:
                stop_diarize_hb.set()
                hb.join(timeout=5.0)
            _emit_progress(progress_callback, "diarize", 1.0)

        compute_type = "float16" if resolved_device == "cuda" else "int8"
        _emit_progress(progress_callback, "transcribe", 0.01)
        stop_transcribe_hb = threading.Event()

        def _transcribe_heartbeat() -> None:
            started = time.monotonic()
            last_soft = 0.01
            while not stop_transcribe_hb.wait(_TRANSCRIBE_HEARTBEAT_SEC):
                elapsed = time.monotonic() - started
                soft = min(
                    _TRANSCRIBE_WARMUP_CAP,
                    (elapsed / _TRANSCRIBE_WARMUP_HORIZON_SEC)
                    * _TRANSCRIBE_WARMUP_CAP,
                )
                soft = max(last_soft, soft)
                last_soft = soft
                _emit_progress(progress_callback, "transcribe", soft)

        hb_tr = threading.Thread(
            target=_transcribe_heartbeat,
            name="stt-transcribe-hb",
            daemon=True,
        )
        hb_tr.start()
        model = acquire_whisper_model(
            whisper_mode=settings.whisper_model,
            device=resolved_device,
            compute_type=compute_type,
        )
        try:
            segments_iter, info = model.transcribe(
                str(path),
                beam_size=settings.beam_size,
                vad_filter=settings.vad_filter,
                language=lang,
                task="transcribe",
                condition_on_previous_text=False,
            )
            duration_hint = float(getattr(info, "duration", 0.0) or 0.0)
            first_segment = True
            for segment in segments_iter:
                if first_segment:
                    stop_transcribe_hb.set()
                    hb_tr.join(timeout=5.0)
                    first_segment = False
                raw_segments.append(
                    {
                        "start": float(segment.start),
                        "end": float(segment.end),
                        "text": segment.text,
                    }
                )
                if duration_hint > 0:
                    ratio = min(1.0, float(segment.end) / duration_hint)
                    mapped = _TRANSCRIBE_WARMUP_CAP + (
                        1.0 - _TRANSCRIBE_WARMUP_CAP
                    ) * ratio
                    _emit_progress(progress_callback, "transcribe", mapped)
        finally:
            stop_transcribe_hb.set()
            hb_tr.join(timeout=5.0)
            if not keep_resident:
                del model
                release_whisper_model()

        if detect_speakers and diarization is not None:
            merged = assign_speakers(raw_segments, diarization)
        else:
            merged = segments_without_speakers(raw_segments)

        duration = duration_hint
        if duration <= 0 and merged:
            duration = merged[-1].end
        _emit_progress(progress_callback, "transcribe", 1.0)
        logger.info(
            "STT done: total=%.1fs segments=%s",
            time.monotonic() - wall_t0,
            len(merged),
        )
        return SttResult(
            segments=merged,
            whisper_model=settings.whisper_model,
            diarization_model=diarization_model,
            duration_sec=duration,
            detect_speakers=detect_speakers,
            profile=settings.name,
        )
    finally:
        stop_diarize_hb.set()
