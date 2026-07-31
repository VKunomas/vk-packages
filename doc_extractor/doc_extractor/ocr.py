"""OCR extraction for images and scanned PDFs via Tesseract."""

from __future__ import annotations

import logging
import mimetypes
import time
from pathlib import Path

import pytesseract
from pdf2image import convert_from_path, pdfinfo_from_path
from pdf2image.exceptions import PDFInfoNotInstalledError, PDFPageCountError
from PIL import Image
from pytesseract import TesseractError

logger = logging.getLogger(__name__)

_DEFAULT_OCR_LANG = "rus+eng"
_PDF_EXTENSIONS: frozenset[str] = frozenset({".pdf"})
_PDF_MIME_TYPES: frozenset[str] = frozenset({"application/pdf"})
_IMAGE_EXTENSIONS: frozenset[str] = frozenset(
    {".png", ".jpg", ".jpeg", ".webp"}
)


def _is_pdf(file_path: str) -> bool:
    suffix = Path(file_path).suffix.lower()
    if suffix in _PDF_EXTENSIONS:
        return True
    mime_type, _ = mimetypes.guess_type(file_path)
    return mime_type in _PDF_MIME_TYPES


def _prepare_image_for_ocr(image: Image.Image) -> Image.Image:
    """Normalize image modes so Tesseract/Pillow handle WebP and PNG reliably."""
    if image.mode in {"RGB", "L"}:
        return image
    return image.convert("RGB")


def _close_images(images: list[Image.Image]) -> None:
    for image in images:
        try:
            image.close()
        except Exception:
            logger.debug("Failed to close OCR page image", exc_info=True)


def _ocr_pdf_page_by_page(file_path: str, lang: str) -> str:
    """
    Rasterize and OCR one PDF page at a time.

    WHY: convert_from_path() on the whole file keeps every page image in RAM
    and can OOM on large scanned PDFs.
    """
    info = pdfinfo_from_path(file_path)
    raw_pages = info.get("Pages", 0)
    try:
        page_count = int(raw_pages)
    except (TypeError, ValueError) as exc:
        raise RuntimeError(
            f"Не удалось определить число страниц PDF: {raw_pages!r}"
        ) from exc
    if page_count < 1:
        return ""

    page_texts: list[str] = []
    phase_started = time.perf_counter()
    for page_number in range(1, page_count + 1):
        page_started = time.perf_counter()
        images = convert_from_path(
            file_path,
            first_page=page_number,
            last_page=page_number,
        )
        try:
            if not images:
                logger.warning(
                    "PDF OCR empty raster: path=%s page=%s",
                    file_path,
                    page_number,
                )
            else:
                image = images[0]
                prepared = _prepare_image_for_ocr(image)
                page_texts.append(
                    pytesseract.image_to_string(prepared, lang=lang)
                )
        finally:
            _close_images(images)

        page_seconds = time.perf_counter() - page_started
        logger.info(
            "PDF OCR page done: path=%s page=%s/%s seconds=%.2f",
            file_path,
            page_number,
            page_count,
            page_seconds,
        )

    concatenated = "\n".join(page_texts)
    logger.info(
        "PDF OCR extracted: path=%s pages=%s chars=%s lang=%s seconds=%.2f",
        file_path,
        page_count,
        len(concatenated),
        lang,
        time.perf_counter() - phase_started,
    )
    return concatenated


def extract_text_with_ocr(
    file_path: str,
    lang: str = _DEFAULT_OCR_LANG,
) -> str:
    """Run Tesseract OCR on a PDF (page images) or a single image file."""
    try:
        if _is_pdf(file_path):
            return _ocr_pdf_page_by_page(file_path, lang)

        suffix = Path(file_path).suffix.lower()
        if suffix not in _IMAGE_EXTENSIONS:
            raise RuntimeError(
                f"OCR поддерживает только изображения "
                f"{', '.join(sorted(_IMAGE_EXTENSIONS))} или PDF"
            )

        started = time.perf_counter()
        with Image.open(file_path) as image:
            prepared = _prepare_image_for_ocr(image)
            text = pytesseract.image_to_string(prepared, lang=lang)
        logger.info(
            "Image OCR extracted: path=%s chars=%s lang=%s seconds=%.2f",
            file_path,
            len(text),
            lang,
            time.perf_counter() - started,
        )
        return text
    except (TesseractError, PDFInfoNotInstalledError, PDFPageCountError, OSError) as exc:
        logger.exception("OCR failed for %s", file_path)
        raise RuntimeError(f"Ошибка OCR: {exc}") from exc
