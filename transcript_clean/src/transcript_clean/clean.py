"""Clean a raw STT transcript. No .env. Pass credentials on every call."""

from __future__ import annotations

import logging

from .chunking import DEFAULT_CHUNK_SIZE, DEFAULT_OVERLAP_SIZE, split_into_chunks
from .prompts_io import load_prompt
from .transport import (
    ChatFn,
    build_chunk_user_message,
    chunk_system_prompt,
    default_chat,
    invoke_chat,
    join_parts,
    require_credentials,
)

logger = logging.getLogger(__name__)


def bundled_prompt(*, dialogue: bool) -> str:
    name = "audio_dialogue.md" if dialogue else "audio_monolog.md"
    return load_prompt(name)


def clean_transcript(
    text: str,
    *,
    api_key: str,
    model: str,
    base_url: str,
    dialogue: bool = False,
    prompt: str | None = None,
    chat: ChatFn | None = None,
    chunk_size: int = DEFAULT_CHUNK_SIZE,
    overlap_size: int = DEFAULT_OVERLAP_SIZE,
) -> str:
    """
    Return a cleaned transcript. dialogue=True uses the interview prompt.

    prompt= replaces the bundled system prompt (versioning door for the app).
    chat= replaces llm_services.chat (testers and local adapters).
    """
    require_credentials(api_key=api_key, model=model, base_url=base_url)
    body = text.strip()
    if not body:
        return ""

    system = prompt if prompt is not None else bundled_prompt(dialogue=dialogue)
    if not system.strip():
        raise ValueError("prompt must not be empty")
    transport = chat if chat is not None else default_chat()
    chunks = split_into_chunks(
        body,
        chunk_size=chunk_size,
        overlap_size=overlap_size,
    )
    if len(chunks) == 1:
        logger.info("clean transcript: single call chars=%s", len(body))
        return invoke_chat(
            transport,
            system=system,
            user=body,
            api_key=api_key,
            model=model,
            base_url=base_url,
        ).strip()

    system_chunked = chunk_system_prompt(system)
    parts: list[str] = []
    logger.info("clean transcript: chunks=%s chars=%s", len(chunks), len(body))
    for chunk in chunks:
        parts.append(
            invoke_chat(
                transport,
                system=system_chunked,
                user=build_chunk_user_message(chunk.text, chunk.previous_context),
                api_key=api_key,
                model=model,
                base_url=base_url,
            )
        )
    return join_parts(parts)
