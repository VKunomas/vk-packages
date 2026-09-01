# rag_core

Синхронный **фасад RAG** для локальных Python-приложений. Импорт: `from rag_core import ask, recursive_split_text, get_vector_store`.

Узкие библиотеки (без `.env` при импорте):

| Пакет | Роль |
|-------|------|
| `text_chunking` | `recursive_split_text(text, chunk_size, overlap)` — размеры обязательны |
| `llm_services` | `chat` / `embed` с явными `api_key` + `model` + `base_url` |
| `vector_store` | `BaseVectorStore` + Chroma; путь и эмбеддер инжектятся |
| `source_catalog` | SQLite-дерево папок/источников; `db_path` обязателен |
| **`rag_core`** | fail-fast `.env`, `ask()` + `system_ask.md`, обёртки с settings |

**Не входит в пакет:** HTTP/FastAPI, UI, парсеры документов (используйте `doc_extractor`). Потоки — на стороне вызывающего кода.

English: [README.md](README.md)

## Установка

С GitHub (соседей ставить той же командой, чтобы pip резолвил именованные зависимости):

```bash
pip install \
  "text_chunking @ git+https://github.com/VKunomas/vk-packages.git#subdirectory=text_chunking" \
  "llm_services @ git+https://github.com/VKunomas/vk-packages.git#subdirectory=llm_services" \
  "vector_store @ git+https://github.com/VKunomas/vk-packages.git#subdirectory=vector_store" \
  "source_catalog @ git+https://github.com/VKunomas/vk-packages.git#subdirectory=source_catalog" \
  "rag_core @ git+https://github.com/VKunomas/vk-packages.git#subdirectory=rag_core"
```

Editable из clone [vk-packages](https://github.com/VKunomas/vk-packages):

```bash
pip install -e ./text_chunking -e ./llm_services -e ./vector_store -e ./source_catalog -e ./rag_core
```

Канонический дом: [VKunomas/vk-packages](https://github.com/VKunomas/vk-packages) (`rag_core/` и соседи).

Нужен файл `.env`, находимый из cwd процесса (`find_dotenv`), **когда импортируете `rag_core`**. Соседние пакеты `.env` не читают.

## Требования (env)

Все ключи обязательны для фасада (без молчаливых default):

| Переменная | Назначение |
|------------|------------|
| `VECTOR_DB_TYPE` | сейчас `chroma` |
| `VECTOR_DB_PATH` | путь для Chroma и `catalog.sqlite` |
| `LLM_API_KEY` | ключ API шлюза chat-completions |
| `LLM_MODEL` | chat-модель для `ask()` |
| `LLM_BASE_URL` | base URL шлюза (OpenRouter, Ollama, vLLM, …) |
| `EMBEDDING_MODEL` | модель эмбеддингов |
| `CHUNK_SIZE` | int, символы (в `text_chunking`) |
| `CHUNK_OVERLAP` | int, символы (в `text_chunking`) |

**Не коммитьте** `.env`, `catalog.sqlite` и каталоги данных Chroma.

## Публичный API

| Символ | Роль |
|--------|------|
| `settings` | загруженный `Settings` |
| `recursive_split_text(text)` | список чанков; размеры из `.env`, если не переданы |
| `get_vector_store()` | `BaseVectorStore` (Chroma) из settings |
| `SourceCatalog()` | дерево folder/source; SQLite рядом с `VECTOR_DB_PATH`, если путь не задан |
| `ask(query, context_chunks)` | ответ LLM по контексту (system prompt: `prompts/system_ask.md`) |
| `SearchHit` | результат поиска |
| `UniversalEmbeddingFunction` | адаптер эмбеддингов (settings + `llm_services.embed`) |

Стабильные экспорты — в `rag_core.__all__`. Приватные модули (`catalog/_db.py` и т.п.) не использовать извне.

Прямой вызов соседей: у `text_chunking.recursive_split_text` **обязательны** `chunk_size` и `overlap` (TypeError без них). У `vector_store.get_vector_store` обязательны путь, эмбеддер и тип.

## System prompt (`ask`)

Канонический system prompt для ответов по контексту лежит в markdown внутри пакета:

- Путь в репо: [`src/rag_core/prompts/system_ask.md`](src/rag_core/prompts/system_ask.md)
- Загружается в runtime через `load_system_prompt()` / `ask()` (`importlib.resources`; файл входит в wheel через `package-data`)
- Форма user-сообщения (собирается в коде, не в markdown): `Question:` + `Context:` с нумерованными чанками `[1] …`

**Как менять промпт:** править `system_ask.md`, переустановить/обновить пакет, перезапустить приложение. Не держать второй экземпляр текста в FastAPI или других consumer’ах.

**Для агентов:** `system_ask.md` — единственный источник правды по политике RAG-чата; не создавать параллельную system-строку в коде приложения.

## Модель данных

Два хранилища рядом с `VECTOR_DB_PATH`:

1. **SQLite** `catalog.sqlite` — иерархия и история загрузок (`source_catalog`)
2. **Chroma** collection `documents` — векторы (`vector_store`); в metadata чанка обязателен `source_id`

### Таблицы

**`nodes`:** `id`, `parent_id` (NULL у корня), `kind` (`folder`|`source`), `name`, `created_at`. Unique `(parent_id, name)`.

**`sources`:** `node_id` PK/FK, `file_hash` UNIQUE, `filename`, `suffix`, `chunks_added`, `ingested_at`, `active` (0/1).

Корневая папка: `Library` (создаётся автоматически).

### Metadata чанка (минимум)

- `source_id` — `nodes.id` источника
- `file_hash`, `filename`, `chunk_index`

## Канонические сценарии

### Ingest в папку

1. Есть `.env`; импорт `rag_core` (settings грузятся при импорте).
2. `store = get_vector_store()`; `catalog = SourceCatalog()`.
3. `folder = catalog.ensure_folder(catalog.root_id(), "Contracts")` (идемпотентно по имени).
4. Извлечь текст снаружи, `chunks = recursive_split_text(text)`.
5. Если `catalog.get_source_by_hash(file_hash)` есть → можно пропустить повторный embed.
6. Рекомендуемый порядок: сначала `register_source`, затем `add_chunks` с metadata `source_id`:

```python
from rag_core import SourceCatalog, get_vector_store, recursive_split_text

store = get_vector_store()
catalog = SourceCatalog()
parent = catalog.ensure_folder(catalog.root_id(), "Inbox")
record = catalog.register_source(
    parent_id=parent.id,
    file_hash=file_hash,
    filename=filename,
    suffix=suffix,
    chunks_added=len(chunks),
)
metadatas = [
    {
        "source_id": record.node_id,
        "file_hash": file_hash,
        "filename": filename,
        "chunk_index": i,
    }
    for i in range(len(chunks))
]
store.add_chunks(chunks, metadatas=metadatas)
```

### Поиск + ask (активные источники)

```python
from rag_core import SourceCatalog, ask, get_vector_store

store = get_vector_store()
catalog = SourceCatalog()
ids = catalog.list_active_source_ids()
hits = store.search("Что такое ККТ?", n_results=3, source_ids=ids)
answer = ask("Что такое ККТ?", [h.text for h in hits])
```

### Папки: move / delete

- `catalog.move_node(node_id, new_parent_id)`
- `source_ids = catalog.delete_node(node_id, recursive=False)` — непустая папка без `recursive=True` → ошибка
- Затем для каждого id: `store.delete_by_source_id(sid)` (удаление из каталога **само** не чистит Chroma)

### Активация для retrieval

- `catalog.set_active(source_id, False)` — не попадёт в поиск, если фильтруете через `list_active_source_ids()`

## Для агентов

- Импортировать пакет только когда в cwd есть валидный `.env`.
- Только публичный API (`rag_core.__all__`). Не править Chroma/SQLite вручную.
- Приложения оставляют `import rag_core`. Второй consumer, которому нужен только чат или только сплит, может импортировать соседние пакеты.
- Порядок ingest: extract → split → `get_source_by_hash` → `register_source` → `add_chunks` с `source_id` → при delete синхронизировать каталог и векторы.
- Ключ идемпотентности: `file_hash` (рекомендуется SHA-256 файла).
- `ask()` **не** ищет сам — только отвечает по переданным чанкам.
- System prompt править в `src/rag_core/prompts/system_ask.md` (попадает в пакет); не дублировать текст в приложении.
- В async — `asyncio.to_thread` для sync-вызовов.
- Ожидаемые ошибки: `ValueError` (env, пустое имя папки, delete непустой папки без `recursive`, неизвестные id); ошибки шлюза LLM из embeddings/`ask`.
- Вызов `text_chunking.recursive_split_text` без размеров → `TypeError`.
- Не коммитить `.env`, `*.sqlite`, каталоги vector DB.
- Источники правды: этот файл, `README.md`, `pyproject.toml`.

## Структура

```
vk-packages/
  text_chunking/
  llm_services/
  vector_store/
  source_catalog/
  rag_core/                 # фасад
    pyproject.toml
    README.md
    README-ru.md
    src/rag_core/
      ask.py
      config.py
      splitting.py          # обёртка → text_chunking
      embeddings.py
      prompts/
        system_ask.md
      catalog/
      vector_store/
```
