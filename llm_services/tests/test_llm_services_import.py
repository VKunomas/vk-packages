"""Import must not require .env."""

from __future__ import annotations

import os

import llm_services


def test_import_does_not_require_env(monkeypatch: object) -> None:
    monkeypatch.delenv("OPENROUTER_API_KEY", raising=False)
    monkeypatch.delenv("LLM_API_KEY", raising=False)
    monkeypatch.delenv("API_KEY", raising=False)
    assert callable(llm_services.chat)
    assert callable(llm_services.embed)
    assert "OPENROUTER_API_KEY" not in os.environ
