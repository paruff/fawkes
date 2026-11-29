# Plan: delete the old copy of ignite.sh

From the repository audit of 2026-11-28 (finding 14). Git keeps the history.

## Verification Strategy

- `git grep ignite.sh.backup` finds only an archived note.
- The bats suites pass; nothing sources the file.
