# doc_extractor

Synchronous text extraction from PDF, images/scanned PDFs (OCR), DOCX, and TXT.

**Non-goals:** no HTTP API, no async interface, no RAG/embeddings. Callers own threading and FastAPI integration.

Russian docs: [README-ru.md](README-ru.md)

Canonical home: [VKunomas/vk-packages](https://github.com/VKunomas/vk-packages) (`doc_extractor/`).

## Install

```bash
pip install "doc_extractor @ git+https://github.com/VKunomas/vk-packages.git#subdirectory=doc_extractor"
# or locally from a vk-packages / VC7 checkout:
pip install -e ./doc_extractor
# VC7 monorepo path:
pip install -e ./packages/doc_extractor
```

## Requirements

- Python >= 3.11
- System (not installed by pip):
  - **Tesseract OCR** (`rus` / `eng` language data as needed)
  - **poppler** (for `pdf2image` PDF rasterization)

## Public API

| Symbol | Input | Output |
|--------|--------|--------|
| `extract_text_from_pdf` | `file_path: str` | `str` |
| `extract_text_with_ocr` | `file_path: str` (PDF or image) | `str` |
| `extract_text_from_docx` | `file_path: str` | `str` |
| `extract_text_from_txt` | `file_path: str` | `str` (UTF-8, fallback CP1251) |

All entry points are **sync**: save the upload to disk first, then pass the path. Empty extract → `""` (caller decides 422).

```python
from doc_extractor import (
    extract_text_from_pdf,
    extract_text_with_ocr,
    extract_text_from_docx,
    extract_text_from_txt,
)

text = extract_text_from_pdf("/path/to/file.pdf")
text = extract_text_with_ocr("/path/to/scan.pdf")  # or .png/.jpg/.jpeg/.webp
text = extract_text_from_docx("/path/to/file.docx")
text = extract_text_from_txt("/path/to/file.txt")
```

## Canonical workflows

1. Stream upload to a temp file with the real suffix (`.pdf`, `.txt`, `.docx`, …).
2. Pick extractor by suffix.
3. Offload with `asyncio.to_thread(extractor, path)` in async apps.
4. Delete the temp file in `finally`.

## For agents

- Use only the four public functions above; do not import submodule internals unless extending the package.
- Always read from a **filesystem path**, never from in-memory bytes at the public API.
- Prefer `extract_text_from_pdf` for born-digital PDFs; use OCR for scans/images.
- TXT decoding: UTF-8 then CP1251; other encodings raise `RuntimeError`.
- Corrupt DOCX raises `RuntimeError` (Russian message today).
- Do not commit secrets, sample PDFs with sensitive data, or large binaries into consumers.
- Source of truth: this README + `pyproject.toml` dependencies; monorepo root is `vk-packages`.
