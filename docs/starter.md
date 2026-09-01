# How to start an app (canon)

Labs (`VC_lesson_*`) are homework snapshots. Do not copy them as a starter. Truth lives in:

| What | Where | Do not |
|------|--------|--------|
| Skills | `~/.cursor/skills/` | copy skills into a project's `.cursor/skills` |
| Rules | that repo's `.cursor/rules/` | expect global `~/.cursor/rules/` |
| Python packages | this GitHub repo | old standalone `VKunomas/doc_extractor.git`; `openrouter_llm` |

## Skills (global only)

Vanilla FastAPI (simple service, local skeleton, no corporate login):

- `fastapi-vanilla-scaffold` — folders, Docker, `.env.example`
- `oceanic-uiux-vanilla` — UI
- `oceanic-history-list-vanilla` — file/job cards: trash + text CTAs; multiple lists via `idPrefix`

React / Next (login, roles, Supabase, CRM):

- `react-app-folders`, `react-login-roles`, `react-app-security`
- `oceanic-uiux-react`, `oceanic-history-list-react` (plus / filters / icons)

Do not mix vanilla and React skills in one repo.

## Rules (per repo)

Vanilla scaffold drops: `000-wsl-env`, `001-core`, `002-data-first`, `003-no-code-in-chat`, `100-backend-fastapi` (StaticFiles on `/`, API `/api/v1/`), Oceanic pointer.

Next product: `000`–`003` plus `110-frontend-react`. Add `100` only if a Python extract worker exists (not a second website).

`110` with always-on “this repo is Next” inside a vanilla app is a mistake. Fix `.cursor` before writing domain code.

## Packages (install only what you need)

- `llm_services` — LLM transport. Key, model, `base_url` are arguments. No vendor default.
- `doc_extractor` — PDF / OCR / DOCX / TXT from a disk path
- `text_chunking`, `vector_store`, `source_catalog`, `rag_core` — RAG only. `source_catalog` is a folder tree for retrieval, not the on-screen history list
- `v2a_prep`, `media_stt`, `transcript_*` — only if audio/video/STT exists

Domain (case, mask, proposal) stays in the app `backend/app/services/` until a second product needs the same meaning.

## Folders

Vanilla: `.cursor/rules/`, `backend/app/` (`api`, `core`, `services`, `main.py`), flat `frontend/` (`index.html`, `styles.css`, `app.js`). No `frontend/src/`.

Scaffold profile is only extra Docker boxes: `api` / `postgres` / `queue`.

Pick a free `PUBLIC_PORT`. Do not reuse 8006 / 8008 / 8010.

## First message to the agent

1. Stack: vanilla FastAPI **or** Next.
2. If vanilla: profile `api` / `postgres` / `queue`.
3. Do not copy skills into the repo. Rules from the scaffold. No `110` unless Next.
4. Packages from this repo, only those named. LLM = `llm_services`. Do not open lesson folders.
5. `.cursor` and scaffold first, then data contracts, then UI. Do not copy another product's domain.
6. File/job lists → vanilla history. CRM leads/users → React history.

Order: rules → scaffold (do not recreate existing `venv` / `.git`) → API/table contracts → services → Oceanic UI → packages when a feature needs them.
