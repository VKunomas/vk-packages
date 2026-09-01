# media_stt

Локальная транскрипция Faster-Whisper, опционально pyannote.

На вход — WAV из `v2a_prep`. `.env` при импорте не читается. Токен HF нужен только при спикерах.

Базовый `pip install -e` — профили и markdown (тесты). Живой Whisper: extra `[stt]` после CUDA torch.

**Не входит:** ffmpeg-демультиплекс, XTTS, HTTP, LLM.

English: [README.md](README.md)

## Для агентов

- Профили без загрузки модели: `media_stt.profiles`.
- `keep_resident` по умолчанию True для STT-воркера.
- Источники правды: этот файл, `README.md`, `pyproject.toml`.
