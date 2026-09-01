# llm_services

Synchronous chat completions and embeddings over a **chat-completions** HTTP API.

Credentials are **function arguments**, not import-time `.env`. There is **no vendor default** `base_url`: the app (lab or document workflow) chooses OpenRouter, a local vLLM/Ollama `/v1` endpoint, or any compatible gateway.

**Non-goals:** pipeline prompts, provider lists, FastAPI, `.env`.

Russian docs: [README-ru.md](README-ru.md)

## Install

```bash
pip install "llm_services @ git+https://github.com/VKunomas/vk-packages.git#subdirectory=llm_services"
# from a vk-packages clone:
pip install -e ./llm_services
```

## Public API

| Symbol | Role |
|--------|------|
| `chat(messages, *, api_key, model, base_url, temperature=...)` | assistant text |
| `embed(texts, *, api_key, model, base_url)` | list of float vectors |
| `ChatMessage` | TypedDict: `role` + `content` |

`api_key`, `model`, and `base_url` are required. Empty `texts` for `embed` returns `[]`.

## For agents

- Do not read `.env` at import.
- Do not ship transcription or RAG prompts here.
- Do not hardcode OpenRouter or any other vendor URL.
- Sync calls; offload with `asyncio.to_thread` in async apps.
- Native Gemini JSON is a future adapter, not this package version.
- Truth sources: this README, `README-ru.md`, `pyproject.toml`.
