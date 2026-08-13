# text_chunking

Recursive character splitting that prefers paragraph, then line, then sentence boundaries.

**Non-goals:** no `.env`, no embeddings, no HTTP. Sizes are never defaulted inside this package.

Russian docs: [README-ru.md](README-ru.md)

Canonical home: [VKunomas/vk-packages](https://github.com/VKunomas/vk-packages) (`text_chunking/`).

## Install

```bash
pip install "text_chunking @ git+https://github.com/VKunomas/vk-packages.git#subdirectory=text_chunking"
# from a vk-packages clone:
pip install -e ./text_chunking
```

Apps that only need RAG should install `rag_core` (it depends on this package).

## Public API

| Symbol | Role |
|--------|------|
| `recursive_split_text(text, chunk_size, overlap)` | overlapping chunk list |

Both `chunk_size` and `overlap` are **required**. The caller supplies them (lab `.env`, ingest args, UI). Empty / whitespace-only text returns `[]`.

Validation: `chunk_size >= 1`, `overlap >= 0`, `overlap < chunk_size`.

## For agents

- Do not add default sizes in this package (hidden hardcoding).
- Do not load dotenv here. Config belongs in the application or `rag_core` facade.
- Sync function; offload with `asyncio.to_thread` in async apps.
- Truth sources: this README, `README-ru.md`, `pyproject.toml`.
