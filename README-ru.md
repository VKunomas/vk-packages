# vk-packages

Общие Python-библиотеки для лабораторных работ AI University и локальных RAG-приложений.

## Структура

```text
vk-packages/
  doc_extractor/   # извлечение текста (PDF, OCR, DOCX, TXT)
  rag_core/        # чанкинг, эмбеддинги, Chroma, каталог источников, ask()
  docs/            # общая документация (UI/UX runbooks и заметки)
```

Вложенной папки `packages/` нет — каждая библиотека на верхнем уровне.

## Установка

```bash
pip install "doc_extractor @ git+https://github.com/VKunomas/vk-packages.git#subdirectory=doc_extractor"
pip install "rag_core @ git+https://github.com/VKunomas/vk-packages.git#subdirectory=rag_core"
```

Editable из clone:

```bash
git clone git@github.com:VKunomas/vk-packages.git
cd vk-packages
pip install -e ./doc_extractor
pip install -e ./rag_core
```

## Документация

См. [docs/](docs/). У каждой библиотеки есть `README.md` (EN) и `README-ru.md` (RU), включая секции для агентов.

## Бывшие отдельные репозитории

- `VKunomas/doc_extractor` → `vk-packages` + `#subdirectory=doc_extractor`
- `VKunomas/rag_core` → `vk-packages` + `#subdirectory=rag_core`
