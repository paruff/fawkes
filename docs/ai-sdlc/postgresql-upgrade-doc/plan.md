# postgresql-upgrade-doc — plan (#2523)

Document the one-way PostgreSQL 17 → 18 upgrade in
`platform/apps/postgresql/README.md`: back up with `pg_dumpall` before the
Application syncs, how to restore into a fresh 17 cluster, and what to check.

## Verification Strategy

1. The issue's verify block, before and after:
   `grep -q 'Upgrading from 17'`, `grep -q 'pg_dumpall'`, `grep -q '2467'`,
   and `pre-commit run --files platform/apps/postgresql/README.md`.
2. Facts trace to sources in the repo: the namespace/pod name from the issue
   (`db-shared-dev-1` in `fawkes`), the procedure reference in
   `docs/ai-sdlc/version-currency/plan.md`, the object-storage gap in #2467/KL-22.
3. No command was executed against any cluster — the commands are documentation;
   the PR says so explicitly.
4. The manifest and image are untouched (`git diff` shows only the README and this
   plan).
