# How to start a project and create a repo

Russian canon (full): [starter-ru.md](starter-ru.md). Use that file. This page is a pointer so English readers find it.

Labs `VC_lesson_*` are homework snapshots, not a product template.

Three cabinets: skills in `~/.cursor/skills/` (do not copy into the repo); rules in that repo’s `.cursor/rules/` (vanilla scaffold copies `000`–`003`, `100`, Oceanic); Python packages from this GitHub repo via `#subdirectory=`, only what the feature needs. LLM transport is `llm_services`, not `openrouter_llm`.

Pick vanilla FastAPI (`fastapi-vanilla-scaffold`, profile `api` / `postgres` / `queue`) or Next (`react-app-folders` + `110`). Do not mix. Empty scaffold criterion: Oceanic page + `GET /api/v1/health`.
