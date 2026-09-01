"""Chat and embeddings. Pass api_key, model, and base_url on every call."""

from .chat import chat
from .constants import DEFAULT_CHAT_TEMPERATURE, EMBED_BATCH_SIZE
from .embed import embed
from .types import ChatMessage

__all__ = [
    "ChatMessage",
    "DEFAULT_CHAT_TEMPERATURE",
    "EMBED_BATCH_SIZE",
    "chat",
    "embed",
]
