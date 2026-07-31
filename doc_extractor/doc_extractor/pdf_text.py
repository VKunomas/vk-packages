"""Fast text extraction for born-digital PDFs via PyMuPDF."""

from __future__ import annotations

import logging

import fitz

logger = logging.getLogger(__name__)


def extract_text_from_pdf(file_path: str) -> str:
    """Extract plain text from all PDF pages and join with newlines."""
    document: fitz.Document | None = None
    try:
        document = fitz.open(file_path)
        page_texts: list[str] = []
        for page_index in range(document.page_count):
            page = document.load_page(page_index)
            page_texts.append(page.get_text("text"))
        concatenated = "\n".join(page_texts)
        logger.info(
            "PDF text extracted: path=%s pages=%s chars=%s",
            file_path,
            document.page_count,
            len(concatenated),
        )
        return concatenated
    finally:
        if document is not None:
            document.close()
