# text_chunking

Рекурсивный чанкинг по символам: сначала абзацы, затем строки, затем предложения.

**Не входит в пакет:** `.env`, эмбеддинги, HTTP. Размеры внутри пакета не подставляются.

English: [README.md](README.md)

Канонический дом: [VKunomas/vk-packages](https://github.com/VKunomas/vk-packages) (`text_chunking/`).

## Установка

```bash
pip install "text_chunking @ git+https://github.com/VKunomas/vk-packages.git#subdirectory=text_chunking"
# из clone vk-packages:
pip install -e ./text_chunking
```

Приложению RAG достаточно поставить `rag_core` (он зависит от этого пакета).

## Публичный API

| Символ | Роль |
|--------|------|
| `recursive_split_text(text, chunk_size, overlap)` | список чанков с overlap |

`chunk_size` и `overlap` **обязательны**. Значения задаёт вызывающий (`.env` лабы, ingest, UI). Пустой / только пробелы текст → `[]`.

Проверки: `chunk_size >= 1`, `overlap >= 0`, `overlap < chunk_size`.

## Для агентов

- Не добавлять default-размеры в пакет (скрытый хардкод).
- Не читать dotenv здесь. Конфиг — в приложении или фасаде `rag_core`.
- Sync-функция; в async — `asyncio.to_thread`.
- Источники правды: этот файл, `README.md`, `pyproject.toml`.
