"""DOCX text extraction via python-docx."""

from __future__ import annotations

import io
import logging
from pathlib import Path

from docx import Document
from docx.opc.exceptions import PackageNotFoundError

logger = logging.getLogger(__name__)


def extract_text_from_docx(file_path: str) -> str:
    """Read a .docx from disk and join paragraph texts."""
    path = Path(file_path)
    try:
        file_bytes = path.read_bytes()
        document = Document(io.BytesIO(file_bytes))
        text = "\n".join(paragraph.text for paragraph in document.paragraphs)
    except PackageNotFoundError as exc:
        logger.exception("Corrupted or invalid DOCX: %s", file_path)
        raise RuntimeError(
            "Не удалось прочитать DOCX: файл повреждён или имеет неверный формат"
        ) from exc
    except (OSError, ValueError, KeyError) as exc:
        logger.exception("DOCX extraction failed for %s", file_path)
        raise RuntimeError(f"Ошибка извлечения текста из DOCX: {exc}") from exc

    logger.info(
        "DOCX extracted: path=%s chars=%s paragraphs=%s",
        file_path,
        len(text),
        len(document.paragraphs),
    )
    return text
