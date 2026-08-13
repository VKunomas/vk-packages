"""OpenRouter chat and embeddings. Pass api_key and model on every call."""

from .chat import chat
from .constants import DEFAULT_BASE_URL, DEFAULT_CHAT_TEMPERATURE, EMBED_BATCH_SIZE
from .embed import embed
from .types import ChatMessage

__all__ = [
    "ChatMessage",
    "DEFAULT_BASE_URL",
    "DEFAULT_CHAT_TEMPERATURE",
    "EMBED_BATCH_SIZE",
    "chat",
    "embed",
]
