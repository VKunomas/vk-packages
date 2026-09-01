# v2a_prep

Видео/аудио-контейнер → WAV (mono, 16 kHz) через ffmpeg. Нарезка длинных файлов с перекрытием и сдвигом таймкода.

**Не входит:** Whisper, HTTP, `.env`. Нужны системные `ffmpeg` и `ffprobe`.

English: [README.md](README.md)

## Для агентов

- `work_dir` передаёт вызывающий код.
- Перед `media_stt` для контейнеров (mp4 и т.д.).
- Источники правды: этот файл, `README.md`, `pyproject.toml`.
