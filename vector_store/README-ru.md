# vector_store

Контракт vector store (`BaseVectorStore`) и backend Chroma. Путь и embedding function **передаются снаружи**. Пакет не читает `.env`.

**Не входит в пакет:** клиент OpenRouter, MMR/rerank, каталог источников, чанкинг.

English: [README.md](README.md)

Канонический дом: [VKunomas/vk-packages](https://github.com/VKunomas/vk-packages) (`vector_store/`).

## Установка

```bash
pip install "vector_store @ git+https://github.com/VKunomas/vk-packages.git#subdirectory=vector_store"
# из clone vk-packages:
pip install -e ./vector_store
```

## Публичный API

| Символ | Роль |
|--------|------|
| `get_vector_store(persist_path, embedding_function, store_type)` | фабрика (сейчас `chroma`) |
| `BaseVectorStore` | `add_chunks` / `search` / `delete_by_source_id` |
| `SearchHit` | строка ранжированного поиска |
| `CallableEmbeddingFunction` | обёртка `embed(texts) -> vectors` для Chroma |
| `stable_chunk_id` | префикс SHA-256 для идемпотентного upsert |

Поиск — текущий ranked query. Фильтр: `source_ids` по metadata `source_id`.

## Для агентов

- Не читать dotenv. Путь, эмбеддер и тип задаёт приложение или фасад `rag_core`.
- Не импортировать `openrouter_llm` из этого пакета — эмбеддинги инжектятся.
- Collection: `documents`. Для фильтра в metadata чанка нужен `source_id`.
- Sync; в async — `asyncio.to_thread`.
- Источники правды: этот файл, `README.md`, `pyproject.toml`.
