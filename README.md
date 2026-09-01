# vk-packages

Shared Python libraries for local apps (RAG, documents, media). Canonical home: this repo.

## Layout

```text
vk-packages/
  llm_services/         # chat + embed; api_key, model, base_url required
  doc_extractor/        # text extraction (PDF, OCR, DOCX, TXT)
  text_chunking/        # recursive split; sizes required
  vector_store/         # BaseVectorStore + Chroma; embedder injected
  source_catalog/       # SQLite folder/source tree (RAG library, not UI lists)
  rag_core/             # facade: .env, ask(), settings-aware wrappers
  v2a_prep/             # ffmpeg → mono 16 kHz WAV
  media_stt/            # Faster-Whisper + optional diarization
  transcript_clean/     # polish STT text
  transcript_tone/      # structured tone JSON
  transcript_summary/   # one or many texts
  docs/                 # starter handbook + UI/UX runbooks
```

No nested `packages/` folder — each library is a top-level installable project.

`openrouter_llm` was removed. Use `llm_services` (no vendor default URL).

## Install

Install **only** what the app needs.

LLM transport:

```bash
pip install "llm_services @ git+https://github.com/VKunomas/vk-packages.git#subdirectory=llm_services"
```

RAG facade together with siblings (named deps, not on PyPI):

```bash
pip install \
  "llm_services @ git+https://github.com/VKunomas/vk-packages.git#subdirectory=llm_services" \
  "text_chunking @ git+https://github.com/VKunomas/vk-packages.git#subdirectory=text_chunking" \
  "vector_store @ git+https://github.com/VKunomas/vk-packages.git#subdirectory=vector_store" \
  "source_catalog @ git+https://github.com/VKunomas/vk-packages.git#subdirectory=source_catalog" \
  "rag_core @ git+https://github.com/VKunomas/vk-packages.git#subdirectory=rag_core"
```

Extractor (independent):

```bash
pip install "doc_extractor @ git+https://github.com/VKunomas/vk-packages.git#subdirectory=doc_extractor"
```

Media pipeline (install the slice you use):

```bash
pip install \
  "llm_services @ git+https://github.com/VKunomas/vk-packages.git#subdirectory=llm_services" \
  "v2a_prep @ git+https://github.com/VKunomas/vk-packages.git#subdirectory=v2a_prep" \
  "media_stt @ git+https://github.com/VKunomas/vk-packages.git#subdirectory=media_stt" \
  "transcript_clean @ git+https://github.com/VKunomas/vk-packages.git#subdirectory=transcript_clean"
```

Editable from a clone:

```bash
git clone git@github.com:VKunomas/vk-packages.git
cd vk-packages
pip install -e ./llm_services
pip install -e ./text_chunking -e ./vector_store -e ./source_catalog -e ./rag_core
pip install -e ./doc_extractor
```

## Docs

Start a new app: [docs/starter-ru.md](docs/starter-ru.md) (Russian) / [docs/starter.md](docs/starter.md).

Each library has `README.md` (EN) and `README-ru.md` (RU), including **For agents** sections.

## Former standalone repos

- `VKunomas/doc_extractor` → `vk-packages` + `#subdirectory=doc_extractor`
- `VKunomas/rag_core` → `vk-packages` + `#subdirectory=rag_core`
- `openrouter_llm` → replaced by `llm_services`
