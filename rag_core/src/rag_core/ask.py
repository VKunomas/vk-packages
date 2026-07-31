"""OpenRouter chat completion for RAG answers."""

from __future__ import annotations

import logging
from functools import lru_cache
from importlib import resources

from openai import OpenAI

from .config import settings

logger = logging.getLogger(__name__)

_OPENROUTER_BASE_URL = "https://openrouter.ai/api/v1"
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
    """Generate an answer grounded in context_chunks via OpenRouter."""
    client = OpenAI(
        api_key=settings.OPENROUTER_API_KEY,
        base_url=_OPENROUTER_BASE_URL,
    )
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
    response = client.chat.completions.create(
        model=settings.LLM_MODEL,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_content},
        ],
        temperature=0.2,
    )
    answer = (response.choices[0].message.content or "").strip()
    logger.info("ask done: answer_chars=%s", len(answer))
    return answer


def _format_context(context_chunks: list[str]) -> str:
    if not context_chunks:
        return "(no context chunks)"
    lines: list[str] = []
    for index, chunk in enumerate(context_chunks, start=1):
        lines.append(f"[{index}] {chunk}")
    return "\n\n".join(lines)
