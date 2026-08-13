# vk-packages

Общие Python-библиотеки для лабораторных работ AI University и локальных RAG-приложений.

## Структура

```text
vk-packages/
  doc_extractor/    # извлечение текста (PDF, OCR, DOCX, TXT)
  text_chunking/    # рекурсивный сплит; размеры обязательны
  openrouter_llm/   # chat + embed; явные credentials
  vector_store/     # BaseVectorStore + Chroma; эмбеддер инжектится
  source_catalog/   # SQLite-дерево папок/источников
  rag_core/         # фасад: .env, ask(), обёртки со settings
  docs/             # общая документация (UI/UX runbooks и заметки)
```

Вложенной папки `packages/` нет — каждая библиотека на верхнем уровне.

Приложения уроков по-прежнему: `from rag_core import ask, recursive_split_text, get_vector_store`.

## Установка

`rag_core` ставить вместе с соседями (именованные зависимости, не PyPI):

```bash
pip install \
  "text_chunking @ git+https://github.com/VKunomas/vk-packages.git#subdirectory=text_chunking" \
  "openrouter_llm @ git+https://github.com/VKunomas/vk-packages.git#subdirectory=openrouter_llm" \
  "vector_store @ git+https://github.com/VKunomas/vk-packages.git#subdirectory=vector_store" \
  "source_catalog @ git+https://github.com/VKunomas/vk-packages.git#subdirectory=source_catalog" \
  "rag_core @ git+https://github.com/VKunomas/vk-packages.git#subdirectory=rag_core"
```

Экстрактор (независимо):

```bash
pip install "doc_extractor @ git+https://github.com/VKunomas/vk-packages.git#subdirectory=doc_extractor"
```

Editable из clone:

```bash
git clone git@github.com:VKunomas/vk-packages.git
cd vk-packages
pip install -e ./doc_extractor
pip install -e ./text_chunking -e ./openrouter_llm -e ./vector_store -e ./source_catalog -e ./rag_core
```

## Документация

См. [docs/](docs/). У каждой библиотеки есть `README.md` (EN) и `README-ru.md` (RU), включая секции для агентов.

## Бывшие отдельные репозитории

- `VKunomas/doc_extractor` → `vk-packages` + `#subdirectory=doc_extractor`
- `VKunomas/rag_core` → `vk-packages` + `#subdirectory=rag_core`
