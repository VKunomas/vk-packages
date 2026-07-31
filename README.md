# vk-packages

Shared Python libraries for AI University labs and local RAG apps.

## Layout

```text
vk-packages/
  doc_extractor/   # text extraction (PDF, OCR, DOCX, TXT)
  rag_core/        # chunking, embeddings, Chroma, source catalog, ask()
  docs/            # shared documentation (UI/UX runbooks, notes)
```

No nested `packages/` folder — each library is a top-level installable project.

## Install

```bash
pip install "doc_extractor @ git+https://github.com/VKunomas/vk-packages.git#subdirectory=doc_extractor"
pip install "rag_core @ git+https://github.com/VKunomas/vk-packages.git#subdirectory=rag_core"
```

Editable from a clone:

```bash
git clone git@github.com:VKunomas/vk-packages.git
cd vk-packages
pip install -e ./doc_extractor
pip install -e ./rag_core
```

## Docs

See [docs/](docs/) for shared notes. Each library also has `README.md` (EN) and `README-ru.md` (RU), including **For agents** sections.

## Former standalone repos

- `VKunomas/doc_extractor` → use `vk-packages` + `#subdirectory=doc_extractor`
- `VKunomas/rag_core` → use `vk-packages` + `#subdirectory=rag_core`
