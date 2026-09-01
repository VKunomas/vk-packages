"""Summarize one or many cleaned texts. No .env. Pass credentials on every call."""

from __future__ import annotations

import logging
from collections.abc import Callable, Sequence
from importlib.resources import files
from typing import Literal

from .chunking import DEFAULT_CHUNK_SIZE, DEFAULT_OVERLAP_SIZE, split_into_chunks

logger = logging.getLogger(__name__)

ChatFn = Callable[..., str]
SummaryDepth = Literal["short", "medium", "detailed"]

_MAX_MAP_ROUNDS = 3
_MAP_CHUNK_SUFFIX = (
    "\n\nCHUNKING RULES:\n"
    "- The user message may include [Previous Context] and [Text to Process].\n"
    "- Treat [Previous Context] as read-only continuity; do NOT summarize it "
    "or include it in the output.\n"
    "- Output ONLY intermediate bullet points for [Text to Process].\n"
    "- Do NOT echo section labels or markdown fences."
)
_DEPTH_FILES: dict[str, str] = {
    "short": "summary_short.md",
    "medium": "summary_medium.md",
    "detailed": "summary_detailed.md",
}


def _load_prompt(filename: str) -> str:
    return files("transcript_summary.prompts").joinpath(filename).read_text(
        encoding="utf-8"
    )


def bundled_prompt(depth: str = "medium") -> str:
    key = depth.strip().lower()
    if key not in _DEPTH_FILES:
        known = ", ".join(sorted(_DEPTH_FILES))
        raise ValueError(f"Unknown summary depth {depth!r}. Use one of: {known}")
    return _load_prompt(_DEPTH_FILES[key])


def bundled_grand_prompt() -> str:
    return _load_prompt("grand_summary.md")


def bundled_map_prompt() -> str:
    return _load_prompt("summary_map.md") + _MAP_CHUNK_SUFFIX


def _require_credentials(*, api_key: str, model: str, base_url: str) -> None:
    if not api_key.strip():
        raise ValueError("api_key must not be empty")
    if not model.strip():
        raise ValueError("model must not be empty")
    if not base_url.strip():
        raise ValueError("base_url must not be empty")


def _default_chat() -> ChatFn:
    from llm_services import chat

    return chat


def _invoke(
    chat: ChatFn,
    *,
    system: str,
    user: str,
    api_key: str,
    model: str,
    base_url: str,
) -> str:
    return chat(
        [
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
        api_key=api_key,
        model=model,
        base_url=base_url,
    ).strip()


def _chunk_user(text: str, previous_context: str) -> str:
    if not previous_context:
        return f"[Text to Process]:\n{text}"
    return (
        f"[Previous Context]:\n{previous_context}\n\n"
        "(Read-only: do not summarize or repeat this context.)\n\n"
        f"[Text to Process]:\n{text}"
    )


def _map_reduce(
    text: str,
    *,
    reduce_prompt: str,
    chat: ChatFn,
    api_key: str,
    model: str,
    base_url: str,
    chunk_size: int,
    overlap_size: int,
) -> str:
    working = text
    map_prompt = bundled_map_prompt()
    for _round in range(_MAX_MAP_ROUNDS):
        if len(working) <= chunk_size:
            break
        chunks = split_into_chunks(
            working,
            chunk_size=chunk_size,
            overlap_size=overlap_size,
        )
        if len(chunks) <= 1:
            break
        mapped: list[str] = []
        for chunk in chunks:
            mapped.append(
                _invoke(
                    chat,
                    system=map_prompt,
                    user=_chunk_user(chunk.text, chunk.previous_context),
                    api_key=api_key,
                    model=model,
                    base_url=base_url,
                )
            )
        working = "\n\n".join(part for part in mapped if part)
        logger.info("summary map round: chunks=%s chars=%s", len(chunks), len(working))
    return _invoke(
        chat,
        system=reduce_prompt,
        user=working,
        api_key=api_key,
        model=model,
        base_url=base_url,
    )


def summarize_text(
    text: str,
    *,
    api_key: str,
    model: str,
    base_url: str,
    depth: str = "medium",
    prompt: str | None = None,
    chat: ChatFn | None = None,
    chunk_size: int = DEFAULT_CHUNK_SIZE,
    overlap_size: int = DEFAULT_OVERLAP_SIZE,
) -> str:
    """Summarize one cleaned transcript. prompt= replaces the depth system prompt."""
    _require_credentials(api_key=api_key, model=model, base_url=base_url)
    body = text.strip()
    if not body:
        return ""
    system = prompt if prompt is not None else bundled_prompt(depth)
    if not system.strip():
        raise ValueError("prompt must not be empty")
    transport = chat if chat is not None else _default_chat()
    logger.info("summarize_text: chars=%s depth=%s", len(body), depth)
    if len(body) <= chunk_size:
        return _invoke(
            transport,
            system=system,
            user=body,
            api_key=api_key,
            model=model,
            base_url=base_url,
        )
    return _map_reduce(
        body,
        reduce_prompt=system,
        chat=transport,
        api_key=api_key,
        model=model,
        base_url=base_url,
        chunk_size=chunk_size,
        overlap_size=overlap_size,
    )


def _join_documents(texts: Sequence[str]) -> str:
    blocks: list[str] = []
    for index, raw in enumerate(texts, start=1):
        body = raw.strip()
        if not body:
            continue
        blocks.append(f"## Document {index}\n\n{body}")
    return "\n\n".join(blocks)


def summarize_many(
    texts: Sequence[str],
    *,
    api_key: str,
    model: str,
    base_url: str,
    depth: str = "medium",
    prompt: str | None = None,
    chat: ChatFn | None = None,
    chunk_size: int = DEFAULT_CHUNK_SIZE,
    overlap_size: int = DEFAULT_OVERLAP_SIZE,
) -> str:
    """
    Synthesize several cleaned transcripts (history-list CTA).

    Default system prompt is grand_summary.md. depth is kept for callers that
    override prompt= with a depth template. Empty items are skipped.
    """
    _require_credentials(api_key=api_key, model=model, base_url=base_url)
    if not texts:
        return ""
    joined = _join_documents(texts)
    if not joined:
        return ""
    system = prompt if prompt is not None else bundled_grand_prompt()
    if not system.strip():
        raise ValueError("prompt must not be empty")
    # depth is validated so a bad value fails even when using the grand prompt.
    bundled_prompt(depth)
    transport = chat if chat is not None else _default_chat()
    logger.info("summarize_many: docs=%s chars=%s", len(texts), len(joined))
    if len(joined) <= chunk_size:
        return _invoke(
            transport,
            system=system,
            user=joined,
            api_key=api_key,
            model=model,
            base_url=base_url,
        )
    return _map_reduce(
        joined,
        reduce_prompt=system,
        chat=transport,
        api_key=api_key,
        model=model,
        base_url=base_url,
        chunk_size=chunk_size,
        overlap_size=overlap_size,
    )
