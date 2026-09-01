"""Structured tone analysis. No .env. Pass credentials on every call."""

from __future__ import annotations

import json
import logging
import re
from collections.abc import Callable
from dataclasses import dataclass, field
from importlib.resources import files

logger = logging.getLogger(__name__)

_LANGUAGE_NAMES = {
    "ru": "Russian",
    "en": "English",
    "es": "Spanish",
    "fr": "French",
    "de": "German",
    "zh": "Chinese",
}


def _language_clause(language: str | None) -> str:
    key = (language or "").strip().lower()
    if not key:
        return (
            "\n\nWrite overall, tone, and notes in the same language as the transcript."
        )
    name = _LANGUAGE_NAMES.get(key, key)
    return (
        f"\n\nCRITICAL: Write overall, tone, and notes in {name}. "
        "Do not use English unless that is the requested language."
    )


@dataclass(frozen=True)
class SpeakerTone:
    label: str
    tone: str
    notes: str = ""


@dataclass(frozen=True)
class UtteranceTone:
    speaker: str
    excerpt: str
    tone: str


@dataclass(frozen=True)
class ToneResult:
    overall: str
    speakers: list[SpeakerTone] = field(default_factory=list)
    utterances: list[UtteranceTone] = field(default_factory=list)
    raw: str = ""


def bundled_prompt() -> str:
    return files("transcript_tone.prompts").joinpath("tone.md").read_text(
        encoding="utf-8"
    )


def _require_credentials(*, api_key: str, model: str, base_url: str) -> None:
    if not api_key.strip():
        raise ValueError("api_key must not be empty")
    if not model.strip():
        raise ValueError("model must not be empty")
    if not base_url.strip():
        raise ValueError("base_url must not be empty")


def _default_chat() -> ChatFn:
    from llm_services import chat

    return chat


def _parse_json_object(text: str) -> dict[str, object] | None:
    stripped = text.strip()
    if stripped.startswith("```"):
        stripped = re.sub(r"^```(?:json)?\s*", "", stripped, flags=re.IGNORECASE)
        stripped = re.sub(r"\s*```$", "", stripped)
    try:
        payload = json.loads(stripped)
    except json.JSONDecodeError:
        match = re.search(r"\{.*\}", stripped, flags=re.DOTALL)
        if not match:
            return None
        try:
            payload = json.loads(match.group(0))
        except json.JSONDecodeError:
            return None
    return payload if isinstance(payload, dict) else None


def _as_str(value: object) -> str:
    return str(value).strip() if value is not None else ""


def parse_tone_payload(raw: str) -> ToneResult:
    """Best-effort JSON parse; fall back to overall=raw if the model drifted."""
    payload = _parse_json_object(raw)
    if payload is None:
        return ToneResult(overall=raw.strip(), raw=raw)

    speakers: list[SpeakerTone] = []
    raw_speakers = payload.get("speakers") or []
    if isinstance(raw_speakers, list):
        for item in raw_speakers:
            if not isinstance(item, dict):
                continue
            label = _as_str(item.get("label"))
            tone = _as_str(item.get("tone"))
            if not label and not tone:
                continue
            speakers.append(
                SpeakerTone(
                    label=label or "unknown",
                    tone=tone,
                    notes=_as_str(item.get("notes")),
                )
            )

    utterances: list[UtteranceTone] = []
    raw_utterances = payload.get("utterances") or []
    if isinstance(raw_utterances, list):
        for item in raw_utterances:
            if not isinstance(item, dict):
                continue
            utterances.append(
                UtteranceTone(
                    speaker=_as_str(item.get("speaker")) or "unknown",
                    excerpt=_as_str(item.get("excerpt")),
                    tone=_as_str(item.get("tone")),
                )
            )

    overall = _as_str(payload.get("overall")) or raw.strip()
    return ToneResult(
        overall=overall,
        speakers=speakers,
        utterances=utterances,
        raw=raw,
    )


def analyze_tone(
    text: str,
    *,
    api_key: str,
    model: str,
    base_url: str,
    language: str | None = None,
    prompt: str | None = None,
    chat: ChatFn | None = None,
) -> ToneResult:
    """
    Return structured tone. prompt= replaces the bundled system prompt.

    language= forces overall/tone/notes into that ISO code (ru, en, …).
    chat= replaces llm_services.chat (testers and local adapters).
    """
    _require_credentials(api_key=api_key, model=model, base_url=base_url)
    body = text.strip()
    if not body:
        return ToneResult(overall="", raw="")

    system = prompt if prompt is not None else bundled_prompt()
    if not system.strip():
        raise ValueError("prompt must not be empty")
    if prompt is None:
        system = f"{system.rstrip()}{_language_clause(language)}"
    transport = chat if chat is not None else _default_chat()
    logger.info("tone analysis: chars=%s", len(body))
    raw = transport(
        [
            {"role": "system", "content": system},
            {"role": "user", "content": body},
        ],
        api_key=api_key,
        model=model,
        base_url=base_url,
    )
    return parse_tone_payload(raw)
