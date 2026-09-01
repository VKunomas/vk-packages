"""Credential validation and mocked HTTP contract."""

from __future__ import annotations

from types import SimpleNamespace
from unittest.mock import MagicMock, patch

import pytest

from llm_services import chat, embed


def test_chat_rejects_empty_api_key() -> None:
    with pytest.raises(ValueError, match="api_key"):
        chat(
            [{"role": "user", "content": "hi"}],
            api_key="  ",
            model="m",
            base_url="http://localhost/v1",
        )


def test_chat_rejects_empty_model() -> None:
    with pytest.raises(ValueError, match="model"):
        chat(
            [{"role": "user", "content": "hi"}],
            api_key="k",
            model="",
            base_url="http://localhost/v1",
        )


def test_chat_rejects_empty_base_url() -> None:
    with pytest.raises(ValueError, match="base_url"):
        chat(
            [{"role": "user", "content": "hi"}],
            api_key="k",
            model="m",
            base_url=" ",
        )


def test_chat_rejects_empty_messages() -> None:
    with pytest.raises(ValueError, match="messages"):
        chat([], api_key="k", model="m", base_url="http://localhost/v1")


def test_embed_rejects_empty_api_key() -> None:
    with pytest.raises(ValueError, match="api_key"):
        embed(["a"], api_key=" ", model="m", base_url="http://localhost/v1")


def test_embed_rejects_empty_model() -> None:
    with pytest.raises(ValueError, match="model"):
        embed(["a"], api_key="k", model="", base_url="http://localhost/v1")


def test_embed_rejects_empty_base_url() -> None:
    with pytest.raises(ValueError, match="base_url"):
        embed(["a"], api_key="k", model="m", base_url="")


def test_embed_empty_texts_returns_empty() -> None:
    assert embed([], api_key="k", model="m", base_url="http://localhost/v1") == []


def test_chat_uses_openai_client() -> None:
    completion = SimpleNamespace(
        choices=[SimpleNamespace(message=SimpleNamespace(content="  ok  "))]
    )
    fake_client = MagicMock()
    fake_client.chat.completions.create.return_value = completion
    with patch("llm_services.chat.OpenAI", return_value=fake_client) as ctor:
        text = chat(
            [{"role": "user", "content": "hi"}],
            api_key="k",
            model="local-model",
            base_url="http://127.0.0.1:11434/v1",
        )
    ctor.assert_called_once_with(api_key="k", base_url="http://127.0.0.1:11434/v1")
    assert text == "ok"


def test_embed_uses_openai_client() -> None:
    item = SimpleNamespace(index=0, embedding=[0.1, 0.2])
    fake_client = MagicMock()
    fake_client.embeddings.create.return_value = SimpleNamespace(data=[item])
    with patch("llm_services.embed.OpenAI", return_value=fake_client) as ctor:
        vectors = embed(
            ["hello"],
            api_key="k",
            model="emb",
            base_url="http://127.0.0.1:8000/v1",
        )
    ctor.assert_called_once_with(api_key="k", base_url="http://127.0.0.1:8000/v1")
    assert vectors == [[0.1, 0.2]]
