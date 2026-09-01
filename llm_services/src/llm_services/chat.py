"""Chat completions with explicit credentials and endpoint."""

from __future__ import annotations

import logging

from openai import OpenAI

from .constants import DEFAULT_CHAT_TEMPERATURE
from .types import ChatMessage

logger = logging.getLogger(__name__)


def chat(
    messages: list[ChatMessage],
    *,
    api_key: str,
    model: str,
    base_url: str,
    temperature: float = DEFAULT_CHAT_TEMPERATURE,
) -> str:
    """Return assistant text. api_key, model, and base_url are required."""
    if not api_key.strip():
        raise ValueError("api_key must not be empty")
    if not model.strip():
        raise ValueError("model must not be empty")
    if not base_url.strip():
        raise ValueError("base_url must not be empty")
    if not messages:
        raise ValueError("messages must not be empty")

    client = OpenAI(api_key=api_key, base_url=base_url)
    logger.info("chat start: model=%s messages=%s", model, len(messages))
    response = client.chat.completions.create(
        model=model,
        messages=messages,
        temperature=temperature,
    )
    answer = (response.choices[0].message.content or "").strip()
    logger.info("chat done: answer_chars=%s", len(answer))
    return answer
