# media_stt

Local Faster-Whisper transcription with optional pyannote diarization.

Pass a WAV from `v2a_prep`. No `.env` at import. `hf_token` is required only when `detect_speakers=True`.

**Non-goals:** ffmpeg extract, XTTS, HTTP, LLM polish.

Russian docs: [README-ru.md](README-ru.md)

## Install

```bash
pip install "media_stt @ git+https://github.com/VKunomas/vk-packages.git#subdirectory=media_stt"
pip install "media_stt[stt] @ git+https://github.com/VKunomas/vk-packages.git#subdirectory=media_stt"
# from a vk-packages clone:
pip install -e ./media_stt
pip install -e "./media_stt[stt]"
```

The base extra is profiles and markdown only (unit tests). `[stt]` pulls Faster-Whisper and pyannote. Install CUDA torch yourself before `[stt]` so pip does not overlay a CPU wheel. ffmpeg is not required here if the caller already produced WAV.

## Public API

| Symbol | Role |
|--------|------|
| `resolve_profile(name)` | `fast` / `basic` / `detailed` / `robust` |
| `transcribe_audio_file(path, *, profile, language, detect_speakers, hf_token, device, keep_resident, ...)` | `SttResult` |
| `segments_to_markdown(segments, ...)` | transcript body |

`robust` uses `large-v3` with VAD and a larger beam. Distil English-only checkpoints are not offered.

`keep_resident=True` (default) leaves Whisper loaded between files on an STT-only worker.

## For agents

- Do not read `.env`.
- Do not import `transcribe_audio_file` in unit tests that must stay GPU-free; use `media_stt.profiles`.
- Truth sources: this README, `README-ru.md`, `pyproject.toml`.
