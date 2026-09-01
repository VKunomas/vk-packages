# Как начать приложение (канон)

Лабы (`VC_lesson_*`) — снимки ДЗ. Не стартовать продукт «как урок». Правда живёт в трёх местах:

| Что | Где | Куда не класть |
|-----|-----|----------------|
| Скилы | `~/.cursor/skills/` | не копировать в `.cursor/skills` проекта |
| Правила | `.cursor/rules/` этого репо | глобальных `~/.cursor/rules/` нет |
| Пакеты Python | этот GitHub-репозиторий | старые `VKunomas/doc_extractor.git`; пакет `openrouter_llm` |

## Скилы (только глобальные)

Vanilla FastAPI (простой сервис, локальный Скелет, без корпоративного логина):

- `fastapi-vanilla-scaffold` — папки, Docker, `.env.example`
- `oceanic-uiux-vanilla` — вид UI
- `oceanic-history-list-vanilla` — файлы/джобы: корзина + текстовые CTA; несколько списков через `idPrefix`

React / Next (логин, роли, Supabase, CRM):

- `react-app-folders`, `react-login-roles`, `react-app-security`
- `oceanic-uiux-react`, `oceanic-history-list-react` (плюс / фильтры / иконки)

Не смешивать vanilla- и React-скилы в одном репо.

## Правила (только в репо)

Vanilla-scaffold кладёт: `000-wsl-env`, `001-core`, `002-data-first`, `003-no-code-in-chat`, `100-backend-fastapi` (StaticFiles на `/`, API `/api/v1/`), указатель Oceanic.

Next-продукт: те же `000`–`003` плюс `110-frontend-react`. Правило `100` — только если есть Python-воркер извлечения текста, и это не второй сайт.

`110` с always-on «этот репо — Next» внутри vanilla — ошибка. Сначала чинить `.cursor`, потом домен.

## Пакеты (только нужное)

- `llm_services` — транспорт LLM. Ключ, модель, `base_url` — аргументы. Вендор не зашит.
- `doc_extractor` — PDF / OCR / DOCX / TXT с диска
- `text_chunking`, `vector_store`, `source_catalog`, `rag_core` — только RAG. `source_catalog` — дерево папок для поиска, не экранный список карточек
- `v2a_prep`, `media_stt`, `transcript_*` — только если есть аудио/видео/STT

Домен (дело, маска, КП) живёт в `backend/app/services/` продукта, пока тот же смысл не нужен второму проекту.

## Папки

Vanilla: `.cursor/rules/`, `backend/app/` (`api`, `core`, `services`, `main.py`), плоский `frontend/` (`index.html`, `styles.css`, `app.js`). Без `frontend/src/`.

Профиль scaffold — только набор Docker: `api` / `postgres` / `queue`.

Свой свободный `PUBLIC_PORT`. Не занимать 8006 / 8008 / 8010.

## Первое сообщение агенту

1. Стек: vanilla FastAPI **или** Next.
2. Если vanilla: профиль `api` / `postgres` / `queue`.
3. Скилы не копировать в репо. Правила из scaffold. Без `110`, если не Next.
4. Пакеты из этого репо, только названные. LLM = `llm_services`. Папки уроков не открывать.
5. Сначала `.cursor` и каркас, потом контракты данных, потом UI. Домен чужого продукта не копировать.
6. Файлы/джобы → vanilla history. Лиды/пользователи → React history.

Порядок: правила → scaffold (не пересоздавать существующие `venv` и `.git`) → контракты API/таблиц → сервисы → Oceanic UI → пакеты по факту фичи.
