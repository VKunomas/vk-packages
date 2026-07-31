# rag_core

Синхронные блоки RAG для локальных Python-приложений:

- fail-fast настройки из `.env`
- рекурсивный чанкинг текста
- эмбеддинги OpenRouter для ChromaDB
- абстракция vector store + backend Chroma
- **каталог источников** (SQLite): папки + документы, флаги active, move/delete
- **`ask()`**: ответ на вопрос по контекстным чанкам через OpenRouter

**Не входит в пакет:** HTTP/FastAPI, UI, парсеры документов (используйте `doc_extractor`). Потоки — на стороне вызывающего кода.

English: [README.md](README.md)

## Установка

```bash
pip install "rag_core @ git+https://github.com/VKunomas/vk-packages.git#subdirectory=rag_core"
# или локально из checkout vk-packages / VC7:
pip install -e ./rag_core
# путь в монорепо VC7:
pip install -e ./packages/rag_core
```

Канонический дом: [VKunomas/vk-packages](https://github.com/VKunomas/vk-packages) (`rag_core/`).

Нужен файл `.env`, находимый из cwd процесса (`find_dotenv` из `python-dotenv`).

## Требования (env)

Все ключи обязательны (без молчаливых default):

| Переменная | Назначение |
|------------|------------|
| `VECTOR_DB_TYPE` | сейчас `chroma` |
| `VECTOR_DB_PATH` | путь для Chroma и `catalog.sqlite` |
| `OPENROUTER_API_KEY` | ключ OpenRouter |
| `LLM_MODEL` | chat-модель для `ask()` |
| `EMBEDDING_MODEL` | модель эмбеддингов |
| `CHUNK_SIZE` | int, символы |
| `CHUNK_OVERLAP` | int, символы |

**Не коммитьте** `.env`, `catalog.sqlite` и каталоги данных Chroma.

## Публичный API

| Символ | Роль |
|--------|------|
| `settings` | загруженный `Settings` |
| `recursive_split_text(text)` | список чанков |
| `get_vector_store()` | `BaseVectorStore` (Chroma) |
| `SourceCatalog()` | дерево folder/source в SQLite |
| `ask(query, context_chunks)` | ответ LLM по контексту (system prompt: `prompts/system_ask.md`) |
| `SearchHit` | результат поиска |
| `UniversalEmbeddingFunction` | адаптер эмбеддингов для Chroma |

Стабильные экспорты — в `rag_core.__all__`. Приватные модули (`catalog/_db.py` и т.п.) не использовать извне.

## System prompt (`ask`)

Канонический system prompt для ответов по контексту лежит в markdown внутри пакета:

- Путь в репо: [`src/rag_core/prompts/system_ask.md`](src/rag_core/prompts/system_ask.md)
- Загружается в runtime через `load_system_prompt()` / `ask()` (`importlib.resources`; файл входит в wheel через `package-data`)
- Форма user-сообщения (собирается в коде, не в markdown): `Question:` + `Context:` с нумерованными чанками `[1] …`

**Как менять промпт:** править `system_ask.md`, переустановить/обновить пакет, перезапустить приложение. Не держать второй экземпляр текста в FastAPI или других consumer’ах.

**Для агентов:** `system_ask.md` — единственный источник правды по политике RAG-чата; не создавать параллельную system-строку в коде приложения.

## Модель данных

Два хранилища рядом с `VECTOR_DB_PATH`:

1. **SQLite** `catalog.sqlite` — иерархия и история загрузок  
2. **Chroma** collection `documents` — векторы; в metadata чанка обязателен `source_id`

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
- Порядок ingest: extract → split → `get_source_by_hash` → `register_source` → `add_chunks` с `source_id` → при delete синхронизировать каталог и векторы.
- Ключ идемпотентности: `file_hash` (рекомендуется SHA-256 файла).
- `ask()` **не** ищет сам — только отвечает по переданным чанкам.
- System prompt править в `src/rag_core/prompts/system_ask.md` (попадает в пакет); не дублировать текст в приложении.
- В async — `asyncio.to_thread` для sync-вызовов.
- Ожидаемые ошибки: `ValueError` (env, пустое имя папки, delete непустой папки без `recursive`, неизвестные id); ошибки OpenRouter/OpenAI из embeddings/`ask`.
- Не коммитить `.env`, `*.sqlite`, каталоги vector DB.
- Источники правды: этот файл, `README.md`, `pyproject.toml`.

## Структура

```
rag_core/                 # корень установки / репо
  pyproject.toml
  README.md
  README-ru.md
  src/rag_core/
    ask.py
    config.py
    splitting.py
    embeddings.py
    prompts/
      system_ask.md
    catalog/
    vector_store/
```
