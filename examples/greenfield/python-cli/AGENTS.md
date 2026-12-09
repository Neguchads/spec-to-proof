# Repository operating guide

## Commands

- Run: `python3 app.py`
- Smoke: `python3 tests/acceptance/smoke.py`

## Boundaries

- Read state/tasks.json and state/progress.txt before selecting one ready task.
- Protect tests/acceptance and this guide using an owner-controlled baseline.
- Do not weaken acceptance checks; request separate approval for oracle changes.
- Keep output and diagnostics separate; no dependencies without justification.
- Record actual evidence and unresolved gates. Do not mark a task verified from a self-report.
- Preserve user changes; recovery never implies permission to reset or delete work.

## Permanent prevention rules

See ERRORS.md for confirmed, reviewed lessons. Keep this guide short.
