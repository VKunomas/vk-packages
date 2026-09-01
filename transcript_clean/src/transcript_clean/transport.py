"""Call a chat-completions function. Default transport is llm_services.chat."""

from __future__ import annotations

from collections.abc import Callable

ChatFn = Callable[..., str]

_CHUNK_SYSTEM_SUFFIX = (
    "\n\nCHUNKING RULES:\n"
    "- The user message may include [Previous Context] and [Text to Process].\n"
    "- Treat [Previous Context] as read-only continuity; do NOT clean "
    "or include it in the output.\n"
    "- Output ONLY the cleaned body for [Text to Process].\n"
    "- Do NOT echo section labels or markdown fences."
)


def require_credentials(*, api_key: str, model: str, base_url: str) -> None:
    if not api_key.strip():
        raise ValueError("api_key must not be empty")
    if not model.strip():
        raise ValueError("model must not be empty")
    if not base_url.strip():
        raise ValueError("base_url must not be empty")


def default_chat() -> ChatFn:
    from llm_services import chat

    return chat


def invoke_chat(
    chat: ChatFn,
    *,
    system: str,
    user: str,
    api_key: str,
    model: str,
    base_url: str,
) -> str:
    messages = [
        {"role": "system", "content": system},
        {"role": "user", "content": user},
    ]
    return chat(
        messages,
        api_key=api_key,
        model=model,
        base_url=base_url,
    )


def build_chunk_user_message(text: str, previous_context: str) -> str:
    if not previous_context:
        return f"[Text to Process]:\n{text}"
    return (
        f"[Previous Context]:\n{previous_context}\n\n"
        "(Read-only: do not clean or repeat this context.)\n\n"
        f"[Text to Process]:\n{text}"
    )


def chunk_system_prompt(system: str) -> str:
    return f"{system}{_CHUNK_SYSTEM_SUFFIX}"


def join_parts(parts: list[str]) -> str:
    return "\n\n".join(part.strip() for part in parts if part.strip())
