# Plan: the chat bots only take input from slash commands

`feedback-bot` served `POST /api/v1/feedback` and `friction-bot` served `POST /api/v1/friction`, next to their slash
commands. Nothing calls either route (confirmed by the owner, 2026-12-10), so both are removed, with the
`FrictionData` model and the README sections that only they used.

Not changed: the slash commands, and the feedback service's own `POST /api/v1/feedback`, which the feedback bot calls.
The bots' `*_logs_total` metrics no longer report `platform="api"`.

## Verification Strategy

- Red: a test per bot posts to the route and expects 404 with nothing sent on. Both got 200.
- Green: service suites `23 passed` (feedback-bot) and `16 passed` (friction-bot).
