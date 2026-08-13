# vk-packages

Shared Python libraries for AI University labs and local RAG apps.

## Layout

```text
vk-packages/
  doc_extractor/    # text extraction (PDF, OCR, DOCX, TXT)
  text_chunking/    # recursive split; sizes required
  openrouter_llm/   # chat + embed; explicit credentials
  vector_store/     # BaseVectorStore + Chroma; embedder injected
  source_catalog/   # SQLite folder/source tree
  rag_core/         # facade: .env, ask(), settings-aware wrappers
  docs/             # shared documentation (UI/UX runbooks, notes)
```

No nested `packages/` folder — each library is a top-level installable project.

Lesson apps keep `from rag_core import ask, recursive_split_text, get_vector_store`.

## Install

Install `rag_core` together with its siblings (named deps, not on PyPI):

```bash
pip install \
  "text_chunking @ git+https://github.com/VKunomas/vk-packages.git#subdirectory=text_chunking" \
  "openrouter_llm @ git+https://github.com/VKunomas/vk-packages.git#subdirectory=openrouter_llm" \
  "vector_store @ git+https://github.com/VKunomas/vk-packages.git#subdirectory=vector_store" \
  "source_catalog @ git+https://github.com/VKunomas/vk-packages.git#subdirectory=source_catalog" \
  "rag_core @ git+https://github.com/VKunomas/vk-packages.git#subdirectory=rag_core"
```

Extractor (independent):

```bash
pip install "doc_extractor @ git+https://github.com/VKunomas/vk-packages.git#subdirectory=doc_extractor"
```

Editable from a clone:

```bash
git clone git@github.com:VKunomas/vk-packages.git
cd vk-packages
pip install -e ./doc_extractor
pip install -e ./text_chunking -e ./openrouter_llm -e ./vector_store -e ./source_catalog -e ./rag_core
```

## Docs

See [docs/](docs/) for shared notes. Each library also has `README.md` (EN) and `README-ru.md` (RU), including **For agents** sections.

## Former standalone repos

- `VKunomas/doc_extractor` → use `vk-packages` + `#subdirectory=doc_extractor`
- `VKunomas/rag_core` → use `vk-packages` + `#subdirectory=rag_core`
