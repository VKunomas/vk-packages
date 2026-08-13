"""Typed chat message payload for OpenRouter / OpenAI-compatible APIs."""

from typing import Literal, TypedDict


class ChatMessage(TypedDict):
    role: Literal["system", "user", "assistant"]
    content: str
