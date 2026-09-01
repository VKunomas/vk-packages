# v2a_prep

Extract a **mono 16 kHz PCM WAV** from video or audio containers (ffmpeg). Optional overlapping time chunks with timestamp offsets for long files.

**Non-goals:** Whisper, diarization, HTTP, `.env`.

Russian docs: [README-ru.md](README-ru.md)

## Install

```bash
pip install "v2a_prep @ git+https://github.com/VKunomas/vk-packages.git#subdirectory=v2a_prep"
# from a vk-packages clone:
pip install -e ./v2a_prep
```

System dependency: **ffmpeg** and **ffprobe** on PATH.

## Public API

| Symbol | Role |
|--------|------|
| `extract_audio_wav(source_path, *, work_dir)` | WAV path under `work_dir` |
| `split_wav_chunks(wav_path, *, work_dir, chunk_sec, overlap_sec)` | list of `WavChunk` (`path`, `start_sec`, `duration_sec`) |
| `probe_duration_sec(path)` | duration in seconds |
| `FfmpegError` | missing binary or failed decode |

## For agents

- Pass `work_dir`; do not use a hidden project root.
- Caller deletes temp files.
- Prefer this package before `media_stt` for mp4/mkv/webm/m4a.
- Truth sources: this README, `README-ru.md`, `pyproject.toml`.
