"""Shared OpenRouter HTTP defaults."""

DEFAULT_BASE_URL = "https://openrouter.ai/api/v1"
# WHY: Google BatchEmbedContents accepts at most 100 requests per batch.
EMBED_BATCH_SIZE = 100
DEFAULT_CHAT_TEMPERATURE = 0.2
