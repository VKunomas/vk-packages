"""Manual smoke test: PDF on disk → doc_extractor → rag_core split/store/search."""

from __future__ import annotations

import sys
from pathlib import Path

from doc_extractor import extract_text_from_pdf

from rag_core import get_vector_store, recursive_split_text, settings

TEST_FILE = "test.pdf"
SAMPLE_QUERY = "Что такое контрольно-кассовая техника?"
_PREVIEW_CHARS = 300
_N_RESULTS = 3


def run_test() -> int:
    script_dir = Path(__file__).resolve().parent
    pdf_path = script_dir / TEST_FILE

    if not pdf_path.is_file():
        print(f"Положи файл {TEST_FILE} рядом со скриптом: {script_dir}")
        return 1

    print(f"Settings: CHUNK_SIZE={settings.CHUNK_SIZE} "
          f"CHUNK_OVERLAP={settings.CHUNK_OVERLAP} "
          f"EMBEDDING_MODEL={settings.EMBEDDING_MODEL}")
    print(f"Chroma path: {settings.resolved_vector_db_path}")
    print(f"PDF: {pdf_path}")

    print("\n1) Extract text from PDF...")
    text = extract_text_from_pdf(str(pdf_path))
    if not text.strip():
        print("FAIL: extracted text is empty")
        return 1
    print(f"Extracted chars: {len(text)}")
    print("--- preview ---")
    print(text[:_PREVIEW_CHARS])
    print("--- end preview ---")

    print("\n2) Split into chunks...")
    chunks = recursive_split_text(text)
    if not chunks:
        print("FAIL: no chunks produced")
        return 1
    print(f"Chunks: {len(chunks)} (first len={len(chunks[0])})")

    print("\n3) Upsert into vector store...")
    store = get_vector_store()
    store.add_chunks(chunks)
    print("First upsert done")

    print("\n4) Upsert again (idempotent ids)...")
    store.add_chunks(chunks)
    print("Second upsert done")

    print(f"\n5) Search: {SAMPLE_QUERY!r}")
    hits = store.search(SAMPLE_QUERY, n_results=_N_RESULTS)
    if not hits:
        print("FAIL: search returned no hits")
        return 1

    print(f"Hits: {len(hits)}")
    for index, hit in enumerate(hits, start=1):
        distance = "n/a" if hit.distance is None else f"{hit.distance:.4f}"
        preview = hit.text[:_PREVIEW_CHARS].replace("\n", " ")
        print(f"\n[{index}] id={hit.id} distance={distance}")
        print(preview)

    print("\nSUCCESS")
    return 0


if __name__ == "__main__":
    sys.exit(run_test())
