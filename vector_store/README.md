# vector_store

Vector store contract (`BaseVectorStore`) plus a Chroma backend. Persist path and embedding function are **injected**. This package does not read `.env`.

**Non-goals:** no OpenRouter client, no MMR/rerank, no source catalog, no chunking.

Russian docs: [README-ru.md](README-ru.md)

Canonical home: [VKunomas/vk-packages](https://github.com/VKunomas/vk-packages) (`vector_store/`).

## Install

```bash
pip install "vector_store @ git+https://github.com/VKunomas/vk-packages.git#subdirectory=vector_store"
# from a vk-packages clone:
pip install -e ./vector_store
```

## Public API

| Symbol | Role |
|--------|------|
| `get_vector_store(persist_path, embedding_function, store_type)` | factory (`chroma` today) |
| `BaseVectorStore` | `add_chunks` / `search` / `delete_by_source_id` |
| `SearchHit` | ranked search row |
| `CallableEmbeddingFunction` | wrap `embed(texts) -> vectors` for Chroma |
| `stable_chunk_id` | SHA-256 prefix for idempotent upserts |

Search is the current ranked query only. Filter with `source_ids` on chunk metadata `source_id`.

## For agents

- Do not load dotenv here. The app or `rag_core` facade supplies path + embedder + type.
- Do not import `openrouter_llm` from this package; inject embeddings.
- Collection name is `documents`. Chunk metadata for filtered search must include `source_id`.
- Sync; offload with `asyncio.to_thread` in async apps.
- Truth sources: this README, `README-ru.md`, `pyproject.toml`.
