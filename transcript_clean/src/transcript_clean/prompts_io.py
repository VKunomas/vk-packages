"""Load bundled markdown prompts via importlib.resources."""

from __future__ import annotations

from importlib.resources import files


def load_prompt(filename: str) -> str:
    return files("transcript_clean.prompts").joinpath(filename).read_text(
        encoding="utf-8"
    )
