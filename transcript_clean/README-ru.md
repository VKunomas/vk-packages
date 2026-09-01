# transcript_clean

Чистка сырого STT-транскрипта через `chat()`. Промпты в пакете, `prompt=` — дверь для версий в приложении. `chat=` — подмена транспорта (тесты и ДО). `.env` при импорте не читается.

English: [README.md](README.md)

## Для агентов

- `dialogue=True` → `audio_dialogue.md`, иначе монолог.
- Ключ, модель и `base_url` обязательны.
- Источники правды: этот файл, `README.md`, `pyproject.toml`.
