"""Fake chat: bundled vs prompt=, JSON parse, empty credentials."""

from __future__ import annotations

from typing import Any

import pytest

from transcript_tone import analyze_tone, bundled_prompt, parse_tone_payload


def _creds() -> dict[str, str]:
    return {
        "api_key": "test-key",
        "model": "test-model",
        "base_url": "http://127.0.0.1:9/v1",
    }


_FAKE_JSON = (
    '{"overall":"calm","speakers":[{"label":"SPEAKER_00","tone":"neutral","notes":""}],'
    '"utterances":[{"speaker":"SPEAKER_00","excerpt":"hello there","tone":"warm"}]}'
)


def test_rejects_empty_api_key() -> None:
    with pytest.raises(ValueError, match="api_key"):
        analyze_tone("hello", api_key=" ", model="m", base_url="http://x")


def test_rejects_empty_model() -> None:
    with pytest.raises(ValueError, match="model"):
        analyze_tone("hello", api_key="k", model=" ", base_url="http://x")


def test_rejects_empty_base_url() -> None:
    with pytest.raises(ValueError, match="base_url"):
        analyze_tone("hello", api_key="k", model="m", base_url="")


def test_empty_text_skips_chat() -> None:
    def boom(*_args: Any, **_kwargs: Any) -> str:
        raise AssertionError("chat must not run for empty text")

    result = analyze_tone("  ", chat=boom, **_creds())
    assert result.overall == ""
    assert result.speakers == []


def test_bundled_prompt_vs_override() -> None:
    captured: list[str] = []

    def fake_chat(messages: list[dict[str, str]], **_kwargs: Any) -> str:
        captured.append(messages[0]["content"])
        return _FAKE_JSON

    result = analyze_tone("hello", chat=fake_chat, **_creds())
    assert result.overall == "calm"
    assert result.speakers[0].label == "SPEAKER_00"
    assert result.utterances[0].excerpt == "hello there"
    assert "valid JSON" in captured[0]
    assert bundled_prompt() in captured[0]
    assert "same language as the transcript" in captured[0]

    captured.clear()
    analyze_tone("hello", language="ru", chat=fake_chat, **_creds())
    assert "Russian" in captured[0]
    assert "valid JSON" in captured[0]

    captured.clear()
    custom = "TONE OVERRIDE PROMPT"
    analyze_tone("hello", prompt=custom, language="ru", chat=fake_chat, **_creds())
    assert captured[0] == custom


def test_parse_fallback_when_not_json() -> None:
    parsed = parse_tone_payload("not json at all")
    assert parsed.overall == "not json at all"
    assert parsed.speakers == []
