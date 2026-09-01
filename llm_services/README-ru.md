# llm_services

Синхронный чат и эмбеддинги по HTTP-контракту chat-completions.

Ключ, модель и `base_url` — **аргументы вызова**, не `.env` при импорте. Дефолтного вендора нет: приложение передаёт облако или локальный шлюз (Ollama/vLLM).

**Не входит:** промпты пайплайна, список провайдеров, FastAPI.

English: [README.md](README.md)

## Установка

```bash
pip install "llm_services @ git+https://github.com/VKunomas/vk-packages.git#subdirectory=llm_services"
# из clone vk-packages:
pip install -e ./llm_services
```

## Для агентов

- Не читать `.env` при импорте.
- Не класть сюда промпты чистки/саммари.
- Не зашивать URL OpenRouter.
- Источники правды: этот файл, `README.md`, `pyproject.toml`.
