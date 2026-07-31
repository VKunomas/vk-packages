"""Synchronous text extraction from PDF, images (OCR), DOCX, and TXT."""

from doc_extractor.docx import extract_text_from_docx
from doc_extractor.ocr import extract_text_with_ocr
from doc_extractor.pdf_text import extract_text_from_pdf
from doc_extractor.txt import extract_text_from_txt

__all__ = [
    "extract_text_from_docx",
    "extract_text_from_pdf",
    "extract_text_from_txt",
    "extract_text_with_ocr",
]
