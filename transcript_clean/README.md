# transcript_clean

Turn a raw STT transcript into readable prose via a chat-completions `chat()` call.

Bundled prompts live in the package. Pass `prompt=` to override (app versioning). Pass `chat=` to inject a fake or a different transport. No `.env` at import.

**Non-goals:** Whisper, HTTP server, export to docx.

Russian docs: [README-ru.md](README-ru.md)

## Install

```bash
pip install \
  "llm_services @ git+https://github.com/VKunomas/vk-packages.git#subdirectory=llm_services" \
  "transcript_clean @ git+https://github.com/VKunomas/vk-packages.git#subdirectory=transcript_clean"
# from a vk-packages clone:
pip install -e ./llm_services -e ./transcript_clean
```

## Public API

| Symbol | Role |
|--------|------|
| `clean_transcript(text, *, api_key, model, base_url, dialogue=False, prompt=None, chat=None, chunk_size=..., overlap_size=...)` | cleaned text |
| `bundled_prompt(*, dialogue)` | factory system prompt |

`api_key`, `model`, and `base_url` are required even when `chat=` is injected.

## For agents

- Do not read `.env`.
- Default `chat` is `llm_services.chat`. Tests must pass a fake `chat=`.
- `dialogue=True` selects `audio_dialogue.md`; otherwise `audio_monolog.md`.
- Truth sources: this README, `README-ru.md`, `pyproject.toml`.
