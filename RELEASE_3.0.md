# Process Consistency Checker 3.0.0 — Project Traceability Audit

## English release notes

A major update to the free, local-first project consistency checker.

- 42 built-in rule codes across process consistency, RACI, decomposition and requirements verification.
- Direct values-only XLSX worksheet import and CSV support.
- Explicit requirements → operations → tests → evidence-reference matrix and coverage.
- Declarative custom requirement rules (no executable code).
- Optional simplified original BPMN DI geometry, with automatic fallback.
- Combined JSON audit report.
- Offline CLI using Python/Playwright Chromium, suitable for CI gates.

All features remain free under MIT, with an English/Russian interface. No server, telemetry or paid AI API is required by the HTML app. Verification statuses and evidence references are declarations; they are not independently validated. The XLSX reader supports values-only tabular data, not formulas or macros. The CLI requires Python and Playwright Chromium; the HTML app does not. No claim of complete BPMN semantic or document validation is made.

If this tool saves you time, please star the repository, contribute a synthetic reproducible example or support the maintainer voluntarily once a verified funding profile is available.

## Как обновить репозиторий

1. Распакуйте GitHub-архив v3.0 в локальную копию существующего репозитория, сохранив `.git` и свою настроенную `.github/FUNDING.yml`, если она существует. Если репозиторий ещё не создан, загрузите содержимое архива в новый публичный репозиторий `process-consistency-checker`.
2. Проверьте `git status` и изменения, затем создайте коммит `Release 3.0.0 — project traceability audit`. Не перезаписывайте чужие изменения без проверки. Загрузите коммит на GitHub.
3. Если Pages уже включён, оставьте прежний адрес и настройки. Иначе Settings → Pages → Deploy from a branch → main / (root).
4. Проверьте открытие страницы, исправленный пример, загрузку `examples/project_registers.xlsx`, аудит требований и экспорт общего отчёта. Затем проверьте Actions.
5. Создайте Release с тегом `v3.0.0` и названием `Process Consistency Checker 3.0 — Project Traceability Audit`; прикрепите автономный ZIP. Используйте английские release notes выше.
6. Если профиль спонсорства ещё не настроен, проверьте доступность выплат и добавьте собственную подтверждённую ссылку через настройки финансирования. Все функции остаются бесплатными. Не публикуйте фиктивный профиль.

Коммерческие результаты не проверены. Цели первоначального 30-дневного эксперимента прежние: 100 уникальных посетителей за доступный 14-дневный интервал, 10 stars, 3 содержательных отзыва, 1 независимый спонсор. Если статистика не подтверждена, оставляйте показатели неизвестными. Не храните конфиденциальные модели и документы в публичном репозитории.
