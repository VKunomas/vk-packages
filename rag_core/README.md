# rag_core

Synchronous **RAG facade** for local Python apps. Keep `from rag_core import ask, recursive_split_text, get_vector_store`.

Narrow libraries (no `.env` at import):

| Package | Role |
|---------|------|
| `text_chunking` | `recursive_split_text(text, chunk_size, overlap)` — sizes required |
| `llm_services` | `chat` / `embed` with explicit `api_key` + `model` + `base_url` |
| `vector_store` | `BaseVectorStore` + Chroma; path and embedder injected |
| `source_catalog` | SQLite folder/source tree; `db_path` required |
| **`rag_core`** | fail-fast `.env`, `ask()` + `system_ask.md`, settings-aware wrappers |

**Non-goals:** no HTTP/FastAPI, no UI, no document parsers (use `doc_extractor`). Callers own threading.

Russian docs: [README-ru.md](README-ru.md)

## Install

From GitHub (siblings in the same command so pip can resolve named deps):

```bash
pip install \
  "text_chunking @ git+https://github.com/VKunomas/vk-packages.git#subdirectory=text_chunking" \
  "llm_services @ git+https://github.com/VKunomas/vk-packages.git#subdirectory=llm_services" \
  "vector_store @ git+https://github.com/VKunomas/vk-packages.git#subdirectory=vector_store" \
  "source_catalog @ git+https://github.com/VKunomas/vk-packages.git#subdirectory=source_catalog" \
  "rag_core @ git+https://github.com/VKunomas/vk-packages.git#subdirectory=rag_core"
```

Editable from a [vk-packages](https://github.com/VKunomas/vk-packages) clone:

```bash
pip install -e ./text_chunking -e ./llm_services -e ./vector_store -e ./source_catalog -e ./rag_core
```

Canonical home: [VKunomas/vk-packages](https://github.com/VKunomas/vk-packages) (`rag_core/` and siblings).

Requires a project `.env` discoverable from the process cwd (`python-dotenv` `find_dotenv`) **when you import `rag_core`**. The sibling packages do not load `.env`.

## Requirements (env)

Every key is mandatory for the facade (no silent defaults):

| Variable | Purpose |
|----------|---------|
| `VECTOR_DB_TYPE` | currently `chroma` |
| `VECTOR_DB_PATH` | relative or absolute path for Chroma + `catalog.sqlite` |
| `LLM_API_KEY` | API key for the chat-completions gateway |
| `LLM_MODEL` | chat model id for `ask()` |
| `LLM_BASE_URL` | gateway base URL (OpenRouter, Ollama, vLLM, …) |
| `EMBEDDING_MODEL` | embedding model id |
| `CHUNK_SIZE` | int, characters (passed into `text_chunking`) |
| `CHUNK_OVERLAP` | int, characters (passed into `text_chunking`) |

Do **not** commit `.env`, `catalog.sqlite`, or Chroma data directories.

## Public API

| Symbol | Role |
|--------|------|
| `settings` | loaded `Settings` instance |
| `recursive_split_text(text)` | chunk list; sizes from `.env` unless you pass them |
| `get_vector_store()` | `BaseVectorStore` (Chroma) using settings path + embedder |
| `SourceCatalog()` | folder/source tree; SQLite next to `VECTOR_DB_PATH` if path omitted |
| `ask(query, context_chunks)` | grounded LLM answer (system prompt: `prompts/system_ask.md`) |
| `SearchHit` | search result dataclass |
| `UniversalEmbeddingFunction` | Chroma embedding adapter (settings + `llm_services.embed`) |

Stable exports are listed in `rag_core.__all__`. Prefer those over private modules (`catalog/_db.py`, etc.).

Direct use of siblings: `text_chunking.recursive_split_text` **requires** `chunk_size` and `overlap` (TypeError if omitted). `vector_store.get_vector_store` requires persist path, embedding function, and type.

## System prompt (`ask`)

Canonical system prompt for grounded answers lives in packaged markdown:

- Path in repo: [`src/rag_core/prompts/system_ask.md`](src/rag_core/prompts/system_ask.md)
- Loaded at runtime by `load_system_prompt()` / `ask()` via `importlib.resources` (included in the wheel through `package-data`)
- User message shape (built in code, not in the markdown file): `Question:` + `Context:` with numbered chunks `[1] …`

**How to change the prompt:** edit `system_ask.md`, reinstall or bump the package, restart the app. Do not keep a second copy in FastAPI or other consumers.

**For agents:** treat `system_ask.md` as the single source of truth for RAG chat policy; do not invent a parallel system string in application code.

## Data model

Two stores next to `VECTOR_DB_PATH`:

1. **SQLite** `catalog.sqlite` — hierarchy and ingest history (`source_catalog`)
2. **Chroma** collection `documents` — embeddings (`vector_store`); chunk metadata must include `source_id`

### Tables

**`nodes`:** `id`, `parent_id` (nullable root), `kind` (`folder`|`source`), `name`, `created_at`. Unique `(parent_id, name)`.

**`sources`:** `node_id` PK/FK, `file_hash` UNIQUE, `filename`, `suffix`, `chunks_added`, `ingested_at`, `active` (0/1).

Root folder name: `Library` (auto-created).

### Chunk metadata (minimum)

- `source_id` — `nodes.id` of the source
- `file_hash`, `filename`, `chunk_index`

## Canonical workflows

### Ingest into a folder

1. Ensure `.env` is present; import `rag_core` (settings load at import).
2. `store = get_vector_store()`; `catalog = SourceCatalog()`.
3. `folder = catalog.ensure_folder(catalog.root_id(), "Contracts")` (idempotent by name).
4. Extract text (external), `chunks = recursive_split_text(text)`.
5. If `catalog.get_source_by_hash(file_hash)` exists → skip re-embed (idempotent).
6. Practical pattern with current API: register first, then upsert:

```python
from rag_core import SourceCatalog, get_vector_store, recursive_split_text

store = get_vector_store()
catalog = SourceCatalog()
parent = catalog.ensure_folder(catalog.root_id(), "Inbox")
# assume file_hash, filename, suffix, chunks already prepared
record = catalog.register_source(
    parent_id=parent.id,
    file_hash=file_hash,
    filename=filename,
    suffix=suffix,
    chunks_added=len(chunks),
)
metadatas = [
    {
        "source_id": record.node_id,
        "file_hash": file_hash,
        "filename": filename,
        "chunk_index": i,
    }
    for i in range(len(chunks))
]
store.add_chunks(chunks, metadatas=metadatas)
```

### Search + ask (active sources)

```python
from rag_core import SourceCatalog, ask, get_vector_store

store = get_vector_store()
catalog = SourceCatalog()
ids = catalog.list_active_source_ids()
hits = store.search("What is KKT?", n_results=3, source_ids=ids)
answer = ask("What is KKT?", [h.text for h in hits])
```

### Folders: move / delete

- `catalog.move_node(node_id, new_parent_id)`
- `source_ids = catalog.delete_node(node_id, recursive=False)` — non-empty folder raises unless `recursive=True`
- Then for each id: `store.delete_by_source_id(sid)` (catalog delete does **not** touch Chroma by itself)

### Activate for retrieval

- `catalog.set_active(source_id, False)` — excluded when you search with `list_active_source_ids()`

## For agents

- Load settings via package import only after cwd has a valid `.env`.
- Use public API only (`rag_core.__all__`). Do not edit Chroma/SQLite by hand.
- Apps should keep `import rag_core`. A second consumer that needs only chat or only split may import sibling packages.
- Ingest order: extract → split → `get_source_by_hash` → `register_source` → `add_chunks` with `source_id` metadata → keep catalog and vectors in sync on delete.
- Idempotency key: `file_hash` (SHA-256 of file bytes recommended).
- `ask()` uses **only** provided context chunks; it does not search by itself.
- Edit the system prompt in `src/rag_core/prompts/system_ask.md` (packaged with the wheel); do not hardcode a second copy in the app.
- Offload sync calls with `asyncio.to_thread` in async apps.
- Errors to expect: `ValueError` missing env / empty folder name / delete non-empty folder without `recursive` / unknown ids; LLM gateway errors bubble from embeddings/`ask`.
- Calling `text_chunking.recursive_split_text` without sizes raises `TypeError`.
- Never commit `.env`, `*.sqlite`, or vector DB directories.
- Truth sources: this README, `README-ru.md`, `pyproject.toml`.

## Layout

```
vk-packages/
  text_chunking/
  llm_services/
  vector_store/
  source_catalog/
  rag_core/                 # facade
    pyproject.toml
    README.md
    README-ru.md
    src/rag_core/
      ask.py
      config.py
      splitting.py          # wrapper → text_chunking
      embeddings.py         # UniversalEmbeddingFunction
      prompts/
        system_ask.md
      catalog/              # settings-aware SourceCatalog
      vector_store/         # no-arg get_vector_store()
```
