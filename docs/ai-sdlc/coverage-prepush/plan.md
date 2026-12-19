# Plan: catch a service's coverage drop before push (#2754)

`make test-coverage-services` runs `scripts/coverage-services.sh` for every service (about 13
minutes), and no hook runs it, so a coverage drop below CI's floor is found only in CI.

Two PRs, so each stays at or under 5 files:

1. **This PR.** `scripts/coverage-services.sh` takes service names as arguments and tests only those.
   With no arguments it tests every service, as before. `scripts/test-coverage-services.sh` gains a
   case where only the named service runs, and one where no names run every service.
2. **Next PR.** A pre-push hook in `.pre-commit-config.yaml` that passes the services changed against
   `origin/main`, with `FAIL_UNDER` at CI's floor; its mapping in `.shift-left.yml`; and a line in the
   `Makefile` help beside `test-all` pointing to `make test-coverage-services`. Stop if the hook takes
   over two minutes for one changed service.

Not changed: the workflows and the floor.

## Verification Strategy

- This PR: `bash scripts/test-coverage-services.sh` fails on `main` on the new "a named service runs
  alone" case, and passes all 7 cases with the change.
- Next PR: `scripts/hooks-doctor.sh` and the parity check pass, and the hook's time for one changed
  service is measured and recorded here.

PR 2 (2026-12-19): hook `coverage-changed-services` runs `scripts/coverage-services.sh` on the
services changed against `origin/main`, with `FAIL_UNDER=60` as in `code-quality.yml`. It's mapped
local-only in `.shift-left.yml`, because CI already runs the script over every service.
`tests/unit/test_coverage_prepush_hook.py` was red (3 failed) before the hook and is green after.
Setting the hook's floor to 59 fails it, so the test follows CI's floor. One service
(`space-metrics`, 747 statements, 92%) took 8 seconds with a warm uv cache, well under the
two-minute stop rule. A cold cache adds the dependency download.
