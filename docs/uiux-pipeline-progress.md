# UI/UX: pipeline progress (Oceanic)

Runbook for reimplementing the **long-running process progress UI** from AI University lesson apps (File & Speech Lab / VC_lesson_6). Use with the Oceanic design system skill (`uiux.mdc` / `oceanic-uiux`).

Russian: [uiux-pipeline-progress-ru.md](uiux-pipeline-progress-ru.md)

## Goal

During a long job the UI must never look “frozen”:

1. Clear **RU status line** (`aria-live`)
2. Optional **spinner** only when work is indeterminate
3. **Staged pipeline bar** (equal segments + notches + stage labels)
4. **Process lock** so the user cannot double-submit or change options mid-run

## Visual building blocks

### 1. Status panel

Container (e.g. `#progress-container.status-panel`), shown only while a run is active.

| Piece | Role |
|-------|------|
| Spinner | Visible mainly for indeterminate extract (`total <= 0`) |
| Headline / text | Short RU message from server or local placeholder loop |
| Meta | Optional `current/total` or elapsed |
| Timer / cost line | Optional; reserve layout height so the panel does not jump |

Reference classes (lesson_6): `.status-panel`, `.status-panel__spinner`, `.status-panel__text`, `.status-panel__meta`.

### 2. Pipeline progress

| Piece | Role |
|-------|------|
| Track + fill | Determinate bar; turquoise accent fill |
| Notches | Markers between stages (`left: i/N * 100%`) |
| Stages list | Equal columns; labels RU; states `is-done` / `is-active` |
| Indeterminate | Track class `is-indeterminate` + animated fill when extract has no total |

Reference classes: `.pipeline-progress`, `__track`, `__fill`, `__notches`, `__notch`, `__stages`.

Accessibility: track has `role="progressbar"`, `aria-valuemin/max/now` when determinate.

### 3. Process lock

- Mark interactive regions with `data-process-lock`.
- While running: `html.is-processing` → locked regions `inert`, dimmed, `pointer-events: none`.
- Primary submit becomes **Abort** (or disabled + separate abort); confirm modal stays usable.
- Custom selects must refuse `open()` when processing.

## Progress math (stages)

Each pipeline stage owns **one equal segment** of the bar.

```text
percent = round( (stageIndex + current/total) / stageCount * 100 )
```

- `stageIndex` from ordered stage ids (0-based).
- If `total <= 0` on extract: do **not** fake a percent — spinner + indeterminate animation.
- Prefer **live server progress** over rotating client placeholder strings once `message` arrives.

Example stage sets (adapt per app):

- Default: `extracting` → `cleaning` → `summarizing`
- With translate: insert `translating` before summarize

Labels are RU in the UI; ids stay English in the API.

## Backend contract (minimal)

Poll (or SSE later) a status endpoint that returns:

| Field | Type | Meaning |
|-------|------|---------|
| `status` | string | `pending` \| `processing` \| `completed` \| `error` |
| `progress` | object \| null | present while in flight |
| `progress.stage` | string | current stage id |
| `progress.current` | int ≥ 0 | completed units in stage |
| `progress.total` | int ≥ 0 | total units; `0` = indeterminate |
| `progress.message` | string | **ready-to-show RU** line (UI does not invent copy) |
| `progress.translating` | bool | optional; switches stage label set |

Lesson_6 reference: `ProcessProgress` / `ProcessStatusResponse` under `backend/app/schemas/process.py`.

Heavy work stays off the event loop (`asyncio.to_thread` / background task). Progress updates are written into task state; UI polls `GET …/status/{task_id}`.

## Frontend behavior checklist

1. On submit: show status panel + pipeline; set `html.is-processing`; start poll timer.
2. Build stage `<li data-stage="…">` + notches for the run’s stage list.
3. On each poll: if `progress.message` → update text; map stage/`current`/`total` → percent + `is-active`/`is-done`.
4. Until first server message: optional short RU placeholder loop (onceSteps / loopSteps) — never replace a live server message with placeholders.
5. On `completed` / `error`: hide progress, clear `is-processing`, show result or error.
6. Abort path: confirm → cancel task → unlock UI.

## What to copy from lesson_6

| Source | Use |
|--------|-----|
| `.cursor/skills/uiux.mdc` | Full Oceanic tokens, locks, scrollbars, modals |
| `frontend/styles.css` blocks for `.status-panel` / `.pipeline-progress` / `html.is-processing` | Visual shell |
| Patterns in `frontend/app.js`: `showProgress`, `applyServerProgress`, `pipelinePercentForProgress` | Behavior (port, do not paste the whole app) |
| `backend/app/schemas/process.py` progress models | API contract |

Do **not** copy whole `app.js`, history/TTS modals, or lesson-specific stages unless the new app needs them.

## For agents

- Implement **contract first** (`progress` fields), then UI binding.
- Keep user-facing progress strings in **Russian**; stage ids in English.
- Single accent for fill/active: turquoise token `--color-accent`.
- Never leave native indeterminate `<progress>` unstyled; use the Oceanic track/fill.
- If the job has no unit count, keep extract indeterminate — do not invent fake totals.
- Point humans to this file + `uiux.mdc`; do not re-derive spacing/colors from scratch.

## Related

- Design system: VC_lesson_6 `.cursor/skills/uiux.mdc` or personal `oceanic-uiux` skill
- Packages monorepo root: [../README.md](../README.md)
