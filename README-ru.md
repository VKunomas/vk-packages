# vk-packages

Общие Python-библиотеки для локальных приложений (RAG, документы, медиа). Канон — этот репозиторий.

## Структура

```text
vk-packages/
  llm_services/         # chat + embed; api_key, model, base_url обязательны
  doc_extractor/        # извлечение текста (PDF, OCR, DOCX, TXT)
  text_chunking/        # рекурсивный сплит; размеры обязательны
  vector_store/         # BaseVectorStore + Chroma; эмбеддер инжектится
  source_catalog/       # SQLite-дерево папок (библиотека RAG, не UI-список)
  rag_core/             # фасад: .env, ask(), обёртки со settings
  v2a_prep/             # ffmpeg → WAV mono 16 kHz
  media_stt/            # Faster-Whisper + опциональная диаризация
  transcript_clean/     # чистка STT
  transcript_tone/      # тон (структура)
  transcript_summary/   # саммари одного или нескольких текстов
  docs/                 # инструкция старта + UI/UX runbooks
```

Вложенной папки `packages/` нет — каждая библиотека на верхнем уровне.

`openrouter_llm` удалён. Транспорт — `llm_services` (URL вендора не зашит).

## Установка

Ставить **только** то, что нужно приложению.

Транспорт LLM:

```bash
pip install "llm_services @ git+https://github.com/VKunomas/vk-packages.git#subdirectory=llm_services"
```

Фасад RAG вместе с соседями (именованные зависимости, не PyPI):

```bash
pip install \
  "llm_services @ git+https://github.com/VKunomas/vk-packages.git#subdirectory=llm_services" \
  "text_chunking @ git+https://github.com/VKunomas/vk-packages.git#subdirectory=text_chunking" \
  "vector_store @ git+https://github.com/VKunomas/vk-packages.git#subdirectory=vector_store" \
  "source_catalog @ git+https://github.com/VKunomas/vk-packages.git#subdirectory=source_catalog" \
  "rag_core @ git+https://github.com/VKunomas/vk-packages.git#subdirectory=rag_core"
```

Экстрактор (независимо):

```bash
pip install "doc_extractor @ git+https://github.com/VKunomas/vk-packages.git#subdirectory=doc_extractor"
```

Медиа-цепочка (нужный срез):

```bash
pip install \
  "llm_services @ git+https://github.com/VKunomas/vk-packages.git#subdirectory=llm_services" \
  "v2a_prep @ git+https://github.com/VKunomas/vk-packages.git#subdirectory=v2a_prep" \
  "media_stt @ git+https://github.com/VKunomas/vk-packages.git#subdirectory=media_stt" \
  "transcript_clean @ git+https://github.com/VKunomas/vk-packages.git#subdirectory=transcript_clean"
```

Editable из clone:

```bash
git clone git@github.com:VKunomas/vk-packages.git
cd vk-packages
pip install -e ./llm_services
pip install -e ./text_chunking -e ./vector_store -e ./source_catalog -e ./rag_core
pip install -e ./doc_extractor
```

## Документация

Старт нового приложения: [docs/starter-ru.md](docs/starter-ru.md). English: [docs/starter.md](docs/starter.md).

У каждой библиотеки есть `README.md` (EN) и `README-ru.md` (RU), включая секции для агентов.

## Бывшие отдельные репозитории

- `VKunomas/doc_extractor` → `vk-packages` + `#subdirectory=doc_extractor`
- `VKunomas/rag_core` → `vk-packages` + `#subdirectory=rag_core`
- `openrouter_llm` → заменён на `llm_services`
