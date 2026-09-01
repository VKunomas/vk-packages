# transcript_summary

Summarize one cleaned transcript (`summarize_text`) or several (`summarize_many`) for a history-list CTA.

Depth: `short` / `medium` / `detailed`. Multi-file default prompt is `grand_summary.md`. `prompt=` override. `chat=` injection. No `.env` at import.

**Non-goals:** Whisper, file export, HTTP.

Russian docs: [README-ru.md](README-ru.md)

## Install

```bash
pip install \
  "llm_services @ git+https://github.com/VKunomas/vk-packages.git#subdirectory=llm_services" \
  "transcript_summary @ git+https://github.com/VKunomas/vk-packages.git#subdirectory=transcript_summary"
# from a vk-packages clone:
pip install -e ./llm_services -e ./transcript_summary
```

## Public API

| Symbol | Role |
|--------|------|
| `summarize_text(text, *, api_key, model, base_url, depth="medium", prompt=None, chat=None, ...)` | one document |
| `summarize_many(texts, *, api_key, model, base_url, depth="medium", prompt=None, chat=None, ...)` | several documents |
| `bundled_prompt(depth)` | short/medium/detailed system prompt |
| `bundled_grand_prompt()` | multi-document synthesis prompt |

`api_key`, `model`, and `base_url` are required even when `chat=` is injected. Long input uses a sync map-reduce (map prompt, then reduce).

## For agents

- Do not read `.env`.
- Default `chat` is `llm_services.chat`. Tests must pass a fake `chat=`.
- Do not put per-file summary inside STT. This package is for a later CTA on selected cards.
- Truth sources: this README, `README-ru.md`, `pyproject.toml`.
