"""Fake chat: depths, prompt=, summarize_many join, map-reduce chunks."""

from __future__ import annotations

from typing import Any

import pytest

from transcript_summary import (
    bundled_grand_prompt,
    bundled_prompt,
    summarize_many,
    summarize_text,
)


def _creds() -> dict[str, str]:
    return {
        "api_key": "test-key",
        "model": "test-model",
        "base_url": "http://127.0.0.1:9/v1",
    }


def test_rejects_empty_api_key() -> None:
    with pytest.raises(ValueError, match="api_key"):
        summarize_text("hello", api_key=" ", model="m", base_url="http://x")


def test_rejects_empty_model() -> None:
    with pytest.raises(ValueError, match="model"):
        summarize_text("hello", api_key="k", model=" ", base_url="http://x")


def test_rejects_empty_base_url() -> None:
    with pytest.raises(ValueError, match="base_url"):
        summarize_text("hello", api_key="k", model="m", base_url="")


def test_unknown_depth() -> None:
    with pytest.raises(ValueError, match="Unknown summary depth"):
        summarize_text("hello", depth="huge", chat=lambda *_a, **_k: "x", **_creds())


def test_empty_text_skips_chat() -> None:
    def boom(*_args: Any, **_kwargs: Any) -> str:
        raise AssertionError("chat must not run for empty text")

    assert summarize_text("  ", chat=boom, **_creds()) == ""
    assert summarize_many(["", "  "], chat=boom, **_creds()) == ""


def test_depth_prompts_and_override() -> None:
    captured: list[str] = []

    def fake_chat(messages: list[dict[str, str]], **_kwargs: Any) -> str:
        captured.append(messages[0]["content"])
        return "SUM"

    summarize_text("body", depth="short", chat=fake_chat, **_creds())
    assert captured[0] == bundled_prompt("short")
    assert "exactly 5 key points" in captured[0]

    captured.clear()
    summarize_text("body", depth="detailed", chat=fake_chat, **_creds())
    assert "7 to 10" in captured[0]

    captured.clear()
    custom = "CUSTOM SUMMARY PROMPT"
    summarize_text("body", prompt=custom, chat=fake_chat, **_creds())
    assert captured[0] == custom


def test_summarize_many_joins_documents() -> None:
    captured_user: list[str] = []
    captured_system: list[str] = []

    def fake_chat(messages: list[dict[str, str]], **_kwargs: Any) -> str:
        captured_system.append(messages[0]["content"])
        captured_user.append(messages[-1]["content"])
        return "GRAND"

    out = summarize_many(
        ["first file text", "second file text"],
        chat=fake_chat,
        **_creds(),
    )
    assert out == "GRAND"
    assert captured_system[0] == bundled_grand_prompt()
    assert "Document 1" in captured_user[0]
    assert "Document 2" in captured_user[0]
    assert "first file text" in captured_user[0]
    assert "second file text" in captured_user[0]


def test_map_reduce_uses_map_then_reduce() -> None:
    systems: list[str] = []

    def fake_chat(messages: list[dict[str, str]], **_kwargs: Any) -> str:
        systems.append(messages[0]["content"])
        return f"MAP{len(systems)}"

    text = "Sentence one. Sentence two. Sentence three. " * 20
    result = summarize_text(
        text,
        depth="medium",
        chat=fake_chat,
        chunk_size=60,
        overlap_size=10,
        **_creds(),
    )
    assert len(systems) >= 2
    assert any("intermediate map" in item.lower() or "partial summary" in item.lower() for item in systems[:-1])
    assert systems[-1] == bundled_prompt("medium")
    assert result.startswith("MAP")
