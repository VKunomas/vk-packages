# openrouter_llm

Синхронный чат и эмбеддинги OpenRouter. Ключ и модель — **аргументы вызова**, не `.env` при импорте.

**Не входит в пакет:** RAG system prompt, типы Chroma, fail-fast settings. `ask()` и `system_ask.md` живут в `rag_core`.

English: [README.md](README.md)

Канонический дом: [VKunomas/vk-packages](https://github.com/VKunomas/vk-packages) (`openrouter_llm/`).

## Установка

```bash
pip install "openrouter_llm @ git+https://github.com/VKunomas/vk-packages.git#subdirectory=openrouter_llm"
# из clone vk-packages:
pip install -e ./openrouter_llm
```

## Публичный API

| Символ | Роль |
|--------|------|
| `chat(messages, *, api_key, model, temperature=..., base_url=...)` | текст ответа |
| `embed(texts, *, api_key, model, base_url=...)` | список векторов |
| `ChatMessage` | TypedDict: `role` + `content` |
| `DEFAULT_BASE_URL` | OpenRouter v1 |

`api_key` и `model` обязательны (keyword). Default `base_url` — OpenRouter. Пустой `texts` у `embed` → `[]`.

## Для агентов

- Не импортировать `rag_core.settings` из этого пакета.
- Не класть сюда Chroma `EmbeddingFunction` — адаптер в `vector_store` / фасаде `rag_core`.
- Не хранить RAG-промпты здесь.
- Sync; в async — `asyncio.to_thread`.
- Источники правды: этот файл, `README.md`, `pyproject.toml`.
