"""Typed chat message payload for chat-completions APIs."""

from typing import Literal, TypedDict


class ChatMessage(TypedDict):
    role: Literal["system", "user", "assistant"]
    content: str
