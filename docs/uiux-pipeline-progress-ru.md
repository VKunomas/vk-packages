# UI/UX: прогресс пайплайна (Oceanic)

Runbook для быстрой реализации **UI длинной операции с прогрессом**, как в лабораторных AI University (File & Speech Lab / VC_lesson_6). Использовать вместе с дизайн-системой Oceanic (`uiux.mdc` / `oceanic-uiux`).

English: [uiux-pipeline-progress.md](uiux-pipeline-progress.md)

## Цель

Пока идёт долгая задача, UI не должен выглядеть «зависшим»:

1. Понятная **строка статуса на русском** (`aria-live`)
2. **Спиннер** только когда прогресс неопределённый
3. **Стадийный pipeline-бар** (равные сегменты + насечки + подписи этапов)
4. **Process lock**, чтобы нельзя было повторно отправить форму и менять опции mid-run

## Визуальные блоки

### 1. Status panel

Контейнер (например `#progress-container.status-panel`), виден только во время прогона.

| Элемент | Роль |
|---------|------|
| Spinner | В основном при indeterminate extract (`total <= 0`) |
| Текст | Короткое RU-сообщение с сервера или локальный placeholder-loop |
| Meta | Опционально `current/total` или elapsed |
| Timer / cost | Опционально; резервировать высоту, чтобы панель не прыгала |

Классы-ориентиры (lesson_6): `.status-panel`, `.status-panel__spinner`, `.status-panel__text`, `.status-panel__meta`.

### 2. Pipeline progress

| Элемент | Роль |
|---------|------|
| Track + fill | Determinate-бар; заливка акцентом turquoise |
| Notches | Границы стадий (`left: i/N * 100%`) |
| Список стадий | Равные колонки; подписи RU; состояния `is-done` / `is-active` |
| Indeterminate | Класс трека `is-indeterminate` + анимация fill, если у extract нет total |

Классы: `.pipeline-progress`, `__track`, `__fill`, `__notches`, `__notch`, `__stages`.

A11y: у трека `role="progressbar"`, `aria-valuemin/max/now` в determinate-режиме.

### 3. Process lock

- Интерактивные зоны помечать `data-process-lock`.
- Во время работы: `html.is-processing` → у зон `inert`, dim, `pointer-events: none`.
- Submit становится **Прервать** (или disabled + отдельный abort); confirm-модалка остаётся доступной.
- Custom select не открывать в режиме processing.

## Математика прогресса

Каждая стадия занимает **равный сегмент** полосы:

```text
percent = round( (stageIndex + current/total) / stageCount * 100 )
```

- `stageIndex` — индекс id стадии (с нуля).
- Если на extract `total <= 0` — **не** выдумывать проценты: спиннер + indeterminate.
- Как только пришёл `message` с сервера — он главнее клиентских placeholder-строк.

Пример наборов стадий (адаптировать под приложение):

- Базовый: `extracting` → `cleaning` → `summarizing`
- С переводом: вставить `translating` перед summarize

В UI подписи на русском; в API id на английском.

## Минимальный контракт бэкенда

Polling (позже можно SSE) status-эндпоинта:

| Поле | Тип | Смысл |
|------|-----|--------|
| `status` | string | `pending` \| `processing` \| `completed` \| `error` |
| `progress` | object \| null | пока задача в полёте |
| `progress.stage` | string | id текущей стадии |
| `progress.current` | int ≥ 0 | завершённые единицы стадии |
| `progress.total` | int ≥ 0 | всего; `0` = indeterminate |
| `progress.message` | string | **готовая RU-строка** для UI |
| `progress.translating` | bool | опционально; переключает набор стадий |

Ориентир lesson_6: `ProcessProgress` / `ProcessStatusResponse` в `backend/app/schemas/process.py`.

Тяжёлая работа — вне event loop; прогресс писать в состояние задачи; UI поллит `GET …/status/{task_id}`.

## Чеклист поведения фронта

1. На submit: показать panel + pipeline; `html.is-processing`; старт poll.
2. Собрать `<li data-stage>` и notches под набор стадий прогона.
3. На каждый poll: обновить текст из `message`; stage/`current`/`total` → percent + классы стадий.
4. До первого server message — короткий RU placeholder-loop; живой `message` не затирать.
5. `completed` / `error`: скрыть прогресс, снять lock, показать результат/ошибку.
6. Abort: confirm → отмена задачи → разблокировка UI.

## Что брать из lesson_6

| Источник | Зачем |
|----------|--------|
| `.cursor/skills/uiux.mdc` | Токены Oceanic, locks, scrollbars, модалки |
| Блоки `frontend/styles.css` для `.status-panel` / `.pipeline-progress` / `is-processing` | Внешний вид |
| Паттерны в `frontend/app.js`: `showProgress`, `applyServerProgress`, `pipelinePercentForProgress` | Поведение (портировать, не копировать весь app) |
| Модели progress в `backend/app/schemas/process.py` | Контракт API |

Не копировать целиком `app.js`, history/TTS и чужие стадии без нужды.

## Для агентов

- Сначала **контракт** `progress`, потом UI.
- Пользовательские строки прогресса — **на русском**; id стадий — English.
- Единственный акцент заливки/active — `--color-accent` (turquoise).
- Не оставлять голый системный `<progress>`; трек/fill Oceanic.
- Нет счётчика единиц — indeterminate extract, без фейкового `total`.
- Источник правды: этот файл + `uiux.mdc`.

## Связанное

- Дизайн-система: VC_lesson_6 `.cursor/skills/uiux.mdc` или skill `oceanic-uiux`
- Корень монорепо: [../README.md](../README.md)
