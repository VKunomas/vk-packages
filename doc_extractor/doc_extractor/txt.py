"""Plain-text extraction from .txt files."""

from __future__ import annotations

import logging
from pathlib import Path

logger = logging.getLogger(__name__)


def extract_text_from_txt(file_path: str) -> str:
    """Read a .txt from disk; try UTF-8, then CP1251."""
    path = Path(file_path)
    try:
        raw = path.read_bytes()
    except OSError as exc:
        logger.exception("TXT read failed for %s", file_path)
        raise RuntimeError(f"Failed to read TXT: {exc}") from exc

    if not raw:
        logger.info("TXT empty: path=%s", file_path)
        return ""

    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        try:
            text = raw.decode("cp1251")
        except UnicodeDecodeError as exc:
            logger.exception("TXT decode failed for %s", file_path)
            raise RuntimeError(
                "Failed to decode TXT: not valid UTF-8 or CP1251"
            ) from exc

    logger.info("TXT extracted: path=%s chars=%s", file_path, len(text))
    return text
