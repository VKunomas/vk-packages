# source_catalog

SQLite-дерево папок и источников документов (флаги active, move/delete). `db_path` **обязателен**. Пакет не читает `.env` и не ходит в Chroma.

**Не входит в пакет:** UI (скилл history-list в приложении), эмбеддинги, чанкинг.

English: [README.md](README.md)

Канонический дом: [VKunomas/vk-packages](https://github.com/VKunomas/vk-packages) (`source_catalog/`).

## Установка

```bash
pip install "source_catalog @ git+https://github.com/VKunomas/vk-packages.git#subdirectory=source_catalog"
# из clone vk-packages:
pip install -e ./source_catalog
```

## Публичный API

| Символ | Роль |
|--------|------|
| `SourceCatalog(db_path)` | открыть/создать SQLite-каталог |
| `CATALOG_NAME` | имя файла по умолчанию `catalog.sqlite` |
| `ROOT_NAME` | корневая папка `Library` |
| `CatalogNode` / `SourceRecord` / `TreeNode` | dataclass’ы |

Удаление из каталога **не** чистит векторы. Вызывающий делает `store.delete_by_source_id` по возвращённым id.

## Для агентов

- Передавать явный `Path` к SQLite. Не читать dotenv здесь.
- Ключ идемпотентности документов: `file_hash`.
- Списки в UI — в приложении (скилл history-list), не в этом пакете.
- Источники правды: этот файл, `README.md`, `pyproject.toml`.
