# transcript_tone

Тональность транскрипта: общая, по спикерам и по отличительным репликам. Структурированный JSON. `prompt=` и `chat=` — как у чистки. `.env` при импорте не читается.

English: [README.md](README.md)

## Для агентов

- Результат: `ToneResult` (overall / speakers / utterances / raw).
- Ключ, модель и `base_url` обязательны.
- Источники правды: этот файл, `README.md`, `pyproject.toml`.
