"""Chat-completions answer for RAG (prompt lives in this package)."""

from __future__ import annotations

import logging
from functools import lru_cache
from importlib import resources

from llm_services import DEFAULT_CHAT_TEMPERATURE, chat

from .config import settings

logger = logging.getLogger(__name__)

_PROMPT_RESOURCE = "system_ask.md"


@lru_cache(maxsize=1)
def load_system_prompt() -> str:
    """Load the ask() system prompt from packaged markdown."""
    prompt_text = (
        resources.files("rag_core.prompts")
        .joinpath(_PROMPT_RESOURCE)
        .read_text(encoding="utf-8")
        .strip()
    )
    if not prompt_text:
        raise RuntimeError(f"Empty system prompt resource: {_PROMPT_RESOURCE}")
    return prompt_text


def ask(query: str, context_chunks: list[str]) -> str:
    """Generate an answer grounded in context_chunks via llm_services.chat."""
    system_prompt = load_system_prompt()
    context_block = _format_context(context_chunks)
    user_content = (
        f"Question:\n{query}\n\n"
        f"Context:\n{context_block}"
    )
    logger.info(
        "ask start: model=%s query_chars=%s chunks=%s",
        settings.LLM_MODEL,
        len(query),
        len(context_chunks),
    )
    answer = chat(
        [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_content},
        ],
        api_key=settings.LLM_API_KEY,
        model=settings.LLM_MODEL,
        base_url=settings.LLM_BASE_URL,
        temperature=DEFAULT_CHAT_TEMPERATURE,
    )
    logger.info("ask done: answer_chars=%s", len(answer))
    return answer


def _format_context(context_chunks: list[str]) -> str:
    if not context_chunks:
        return "(no context chunks)"
    lines: list[str] = []
    for index, chunk in enumerate(context_chunks, start=1):
        lines.append(f"[{index}] {chunk}")
    return "\n\n".join(lines)
