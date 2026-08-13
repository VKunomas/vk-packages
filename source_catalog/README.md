# source_catalog

SQLite tree of folders and document sources (active flags, move/delete). `db_path` is **required**. This package does not read `.env` and does not talk to Chroma.

**Non-goals:** no UI (use the history-list skill in the app), no embeddings, no chunking.

Russian docs: [README-ru.md](README-ru.md)

Canonical home: [VKunomas/vk-packages](https://github.com/VKunomas/vk-packages) (`source_catalog/`).

## Install

```bash
pip install "source_catalog @ git+https://github.com/VKunomas/vk-packages.git#subdirectory=source_catalog"
# from a vk-packages clone:
pip install -e ./source_catalog
```

## Public API

| Symbol | Role |
|--------|------|
| `SourceCatalog(db_path)` | open/create SQLite catalog |
| `CATALOG_NAME` | default filename `catalog.sqlite` |
| `ROOT_NAME` | auto-created root folder `Library` |
| `CatalogNode` / `SourceRecord` / `TreeNode` | dataclasses |

Catalog delete does **not** remove vector chunks. Caller must `store.delete_by_source_id` for returned ids.

## For agents

- Pass an explicit `Path` to the SQLite file. Do not load dotenv here.
- Idempotency key for documents: `file_hash`.
- UI lists belong in the app (Oceanic history-list skill), not this package.
- Truth sources: this README, `README-ru.md`, `pyproject.toml`.
