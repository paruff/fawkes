# remove-deploy-local — plan (#2394)

`infra/local-dev/deploy-local.sh` installs Jenkins, Mattermost, Bitnami
PostgreSQL and Backstage with no `--version`, and Argo CD from the moving
`stable` branch. `scripts/dev-up.sh` (via `make dev-up`) already does the same
job with pinned versions, so the unversioned path is deleted rather than
pinned (ADR-040).

Two small PRs, in order:

1. Point the remaining hints and fixtures at `make dev-up`
   (`CODING_STANDARDS.md`, `docs/runbooks/index.md`,
   `docs/ai/foundation-7-platform-quality-guide.md`, the RAG indexing fixture,
   the Foundation 7 issue data).
2. Delete the script, drop the `deploy-local` target, make `dev-loop` depend on
   `dev-up`, and remove the `#2394` rows from `tests/unit/version_pin_exceptions.yaml`
   and the version inventory.

## Verification Strategy

- `! git grep -nE 'make deploy-local|infra/local-dev/deploy-local' -- ':!docs/archive' ':!docs/ai-sdlc' ':!reports'`
  — fails before, clean after PR 2.
- `pytest -q tests/unit/test_version_pins.py` — the `chart:mattermost-team-edition`
  and `:postgresql` exceptions naming #2394 must be removed, and the guard fails
  on a stale entry, so a green run proves both the script and the rows are gone.
- `make -n dev-loop` — must resolve to `dev-up` plus `test-live` without
  referencing the deleted script.
- `pre-commit run --files` on every touched file, plus the push hooks
  (artifact chain, PR size, unit tests).
