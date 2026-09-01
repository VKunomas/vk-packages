# transcript_tone

Structured tone analysis of a cleaned transcript (overall + per speaker + distinctive lines).

Bundled prompt in the package. `prompt=` override. `chat=` injection. No `.env` at import.

**Non-goals:** Whisper, summarization, HTTP.

Russian docs: [README-ru.md](README-ru.md)

## Install

```bash
pip install \
  "llm_services @ git+https://github.com/VKunomas/vk-packages.git#subdirectory=llm_services" \
  "transcript_tone @ git+https://github.com/VKunomas/vk-packages.git#subdirectory=transcript_tone"
# from a vk-packages clone:
pip install -e ./llm_services -e ./transcript_tone
```

## Public API

| Symbol | Role |
|--------|------|
| `analyze_tone(text, *, api_key, model, base_url, language=None, prompt=None, chat=None)` | `ToneResult` |
| `bundled_prompt()` | factory system prompt |
| `ToneResult` | `overall`, `speakers`, `utterances`, `raw` |

`api_key`, `model`, and `base_url` are required even when `chat=` is injected.

## For agents

- Do not read `.env`.
- Default `chat` is `llm_services.chat`. Tests must pass a fake `chat=`.
- `language=` (ISO code) steers `overall`/`tone`/`notes` into that language; bundled prompt already matches the transcript language.
- Parser accepts JSON; if the model drifts, `overall` becomes the raw string.
- Truth sources: this README, `README-ru.md`, `pyproject.toml`.
