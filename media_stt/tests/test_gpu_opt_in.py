"""Live Whisper load is opt-in (pytest --run-gpu). Default suite stays CPU-free."""

from __future__ import annotations

import pytest

pytestmark = pytest.mark.gpu


def test_stt_extra_is_importable() -> None:
    pytest.importorskip("faster_whisper")
    from media_stt.gpu import acquire_whisper_model

    assert callable(acquire_whisper_model)
