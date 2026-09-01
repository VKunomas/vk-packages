"""Fake chat: bundled vs prompt=, chunking, empty credentials."""

from __future__ import annotations

from typing import Any

import pytest

from transcript_clean import bundled_prompt, clean_transcript


def _creds() -> dict[str, str]:
    return {
        "api_key": "test-key",
        "model": "test-model",
        "base_url": "http://127.0.0.1:9/v1",
    }


def test_rejects_empty_api_key() -> None:
    with pytest.raises(ValueError, match="api_key"):
        clean_transcript("hello", api_key=" ", model="m", base_url="http://x")


def test_rejects_empty_model() -> None:
    with pytest.raises(ValueError, match="model"):
        clean_transcript("hello", api_key="k", model=" ", base_url="http://x")


def test_rejects_empty_base_url() -> None:
    with pytest.raises(ValueError, match="base_url"):
        clean_transcript("hello", api_key="k", model="m", base_url="")


def test_empty_text_skips_chat() -> None:
    def boom(*_args: Any, **_kwargs: Any) -> str:
        raise AssertionError("chat must not run for empty text")

    assert clean_transcript("  ", chat=boom, **_creds()) == ""


def test_bundled_monolog_vs_custom_prompt() -> None:
    captured: list[list[dict[str, str]]] = []

    def fake_chat(messages: list[dict[str, str]], **_kwargs: Any) -> str:
        captured.append(messages)
        return "CLEANED"

    factory = bundled_prompt(dialogue=False)
    out = clean_transcript("raw um text", chat=fake_chat, **_creds())
    assert out == "CLEANED"
    assert factory in captured[0][0]["content"]
    assert "DO NOT summarize" in captured[0][0]["content"]
    assert "Do not invent closings" in captured[0][0]["content"]

    captured.clear()
    custom = "CUSTOM SYSTEM PROMPT FOR TESTS"
    clean_transcript("raw", prompt=custom, chat=fake_chat, **_creds())
    assert captured[0][0]["content"] == custom


def test_dialogue_prompt() -> None:
    captured: list[str] = []

    def fake_chat(messages: list[dict[str, str]], **_kwargs: Any) -> str:
        captured.append(messages[0]["content"])
        return "ok"

    clean_transcript("SPEAKER_00: hi", dialogue=True, chat=fake_chat, **_creds())
    assert "SPEAKER_00" in captured[0]
    assert "interview" in captured[0].lower() or "Speaker" in captured[0]


def test_chunking_joins_fake_chat() -> None:
    calls: list[str] = []
    systems: list[str] = []

    def fake_chat(messages: list[dict[str, str]], **_kwargs: Any) -> str:
        systems.append(messages[0]["content"])
        calls.append(messages[-1]["content"])
        return f"part{len(calls)}"

    text = "AAAA. " * 40
    result = clean_transcript(
        text,
        chat=fake_chat,
        chunk_size=40,
        overlap_size=8,
        **_creds(),
    )
    assert len(calls) >= 2
    assert "part1" in result and "part2" in result
    assert "[Text to Process]" in calls[0]
    assert "CHUNKING RULES" in systems[0]
