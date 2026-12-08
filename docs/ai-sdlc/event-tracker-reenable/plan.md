# Plan: the event tracker sends what it queued when re-enabled (#2862)

`EventTracker.setEnabled(true)` set `initialized` before calling `initialize()`, which then returned early, so events
tracked while disabled were never sent, and the queue grew without bound. Now `initialize()` alone sets the flag
(`setEnabled(false)` clears it), and the queue keeps the newest `MAX_QUEUED_EVENTS` (100).

Found while fixing, not changed here: `trackCustom()` calls Plausible directly and ignores whether tracking is disabled.

## Verification Strategy

- Red: the #2862 `it.failing` turned into a plain `it` failed, as did a new test for the cap (with the cap line removed).
- Green: `14 passed` in `src/analytics`; `tsc --noEmit` clean; ESLint warnings unchanged from `main`.
