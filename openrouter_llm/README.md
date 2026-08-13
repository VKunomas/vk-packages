# openrouter_llm

Synchronous OpenRouter chat completions and embeddings. Credentials are **function arguments**, not import-time `.env`.

**Non-goals:** no RAG system prompt, no Chroma types, no fail-fast settings. RAG `ask()` and `system_ask.md` live in `rag_core`.

Russian docs: [README-ru.md](README-ru.md)

Canonical home: [VKunomas/vk-packages](https://github.com/VKunomas/vk-packages) (`openrouter_llm/`).

## Install

```bash
pip install "openrouter_llm @ git+https://github.com/VKunomas/vk-packages.git#subdirectory=openrouter_llm"
# from a vk-packages clone:
pip install -e ./openrouter_llm
```

## Public API

| Symbol | Role |
|--------|------|
| `chat(messages, *, api_key, model, temperature=..., base_url=...)` | assistant text |
| `embed(texts, *, api_key, model, base_url=...)` | list of float vectors |
| `ChatMessage` | TypedDict: `role` + `content` |
| `DEFAULT_BASE_URL` | OpenRouter v1 endpoint |

`api_key` and `model` are required keyword arguments. Default `base_url` is OpenRouter. Empty `texts` for `embed` returns `[]`.

## For agents

- Do not import `rag_core.settings` from this package.
- Do not add a Chroma `EmbeddingFunction` here; that adapter belongs in `vector_store` / the `rag_core` facade.
- Do not ship RAG policy prompts here.
- Sync calls; offload with `asyncio.to_thread` in async apps.
- Truth sources: this README, `README-ru.md`, `pyproject.toml`.
