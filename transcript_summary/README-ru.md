# transcript_summary

Саммари одного текста или нескольких (CTA по выбранным карточкам). Глубина short/medium/detailed; многофайловый режим — `grand_summary.md`. `prompt=` и `chat=` — как у чистки. `.env` при импорте не читается.

English: [README.md](README.md)

## Для агентов

- Не встраивать саммари в пайплайн каждого файла — это шаг списка.
- Ключ, модель и `base_url` обязательны.
- Источники правды: этот файл, `README.md`, `pyproject.toml`.
