"""Exclusive GPU residency for Whisper and pyannote (no XTTS)."""

from __future__ import annotations

import gc
import logging
import os
import threading
from typing import Any

logger = logging.getLogger(__name__)

_DIARIZATION_PIPELINE = "pyannote/speaker-diarization-3.1"
_lock = threading.Lock()
_whisper_model: Any | None = None
_whisper_key: tuple[str, str, str] | None = None
_diarization_pipeline: Any | None = None
_diarization_key: tuple[str, str] | None = None


def diarization_pipeline_id() -> str:
    return _DIARIZATION_PIPELINE


def _empty_cuda() -> None:
    try:
        import torch

        if torch.cuda.is_available():
            torch.cuda.synchronize()
            torch.cuda.empty_cache()
    except Exception:
        logger.debug("torch.cuda.empty_cache skipped", exc_info=True)


def _hard_release_gpu_object(obj: object, *, label: str) -> None:
    logger.info("GPU VRAM: unload %s", label)
    del obj
    gc.collect()
    _empty_cuda()


def _unload_whisper_unlocked() -> None:
    global _whisper_model, _whisper_key
    if _whisper_model is None:
        return
    model = _whisper_model
    _whisper_model = None
    _whisper_key = None
    _hard_release_gpu_object(model, label="Whisper")


def _unload_diarization_unlocked() -> None:
    global _diarization_pipeline, _diarization_key
    if _diarization_pipeline is None:
        return
    pipeline = _diarization_pipeline
    _diarization_pipeline = None
    _diarization_key = None
    _hard_release_gpu_object(pipeline, label="pyannote")


def _patch_hf_hub_auth_compat() -> None:
    import huggingface_hub
    import huggingface_hub.file_download as file_download

    original = file_download.hf_hub_download

    def _compat_hf_hub_download(*args: object, **kwargs: object) -> object:
        if "use_auth_token" in kwargs:
            auth = kwargs.pop("use_auth_token")
            if "token" not in kwargs:
                kwargs["token"] = auth
        return original(*args, **kwargs)

    file_download.hf_hub_download = _compat_hf_hub_download  # type: ignore[assignment]
    huggingface_hub.hf_hub_download = _compat_hf_hub_download  # type: ignore[assignment]


def acquire_diarization_pipeline(*, hf_token: str, device: str) -> Any:
    """Load pyannote; unload Whisper first (one heavy resident)."""
    global _diarization_pipeline, _diarization_key
    key = (device, _DIARIZATION_PIPELINE)
    with _lock:
        _unload_whisper_unlocked()
        if _diarization_pipeline is not None and _diarization_key == key:
            return _diarization_pipeline

        _unload_diarization_unlocked()
        _patch_hf_hub_auth_compat()
        os.environ.setdefault("HF_TOKEN", hf_token)
        os.environ.setdefault("HUGGINGFACE_HUB_TOKEN", hf_token)

        from pyannote.audio import Pipeline

        logger.info("GPU VRAM: load pyannote device=%s", device)
        pipeline = Pipeline.from_pretrained(
            _DIARIZATION_PIPELINE,
            use_auth_token=hf_token,
        )
        if pipeline is None:
            raise RuntimeError(
                "Failed to load pyannote pipeline "
                f"(check access to {_DIARIZATION_PIPELINE} and HF token)"
            )
        if device == "cuda":
            import torch

            pipeline.to(torch.device("cuda"))
        _diarization_pipeline = pipeline
        _diarization_key = key
        return pipeline


def release_diarization_pipeline() -> None:
    with _lock:
        _unload_diarization_unlocked()


def acquire_whisper_model(
    *,
    whisper_mode: str,
    device: str,
    compute_type: str,
) -> Any:
    """Load Faster-Whisper; unload pyannote first."""
    global _whisper_model, _whisper_key
    key = (whisper_mode, device, compute_type)
    with _lock:
        _unload_diarization_unlocked()
        if _whisper_model is not None and _whisper_key == key:
            return _whisper_model

        _unload_whisper_unlocked()
        from faster_whisper import WhisperModel

        logger.info(
            "GPU VRAM: load Whisper mode=%s device=%s compute=%s",
            whisper_mode,
            device,
            compute_type,
        )
        model = WhisperModel(
            whisper_mode,
            device=device,
            compute_type=compute_type,
        )
        _whisper_model = model
        _whisper_key = key
        return model


def release_whisper_model() -> None:
    with _lock:
        _unload_whisper_unlocked()
