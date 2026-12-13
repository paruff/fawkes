# Plan: raise the per-service coverage floor to 60% (#2714)

The last item of #2714: with `tests/bdd` retired, `scripts/coverage-services.sh` has no NO RESULT row, so the floor
can rise to the lowest service now reached. A full local run gives devex-survey-automation 61%, nps 62%, vsm 69%, and 73%
or more for every other service. `FAIL_UNDER` in `code-quality.yml` goes from 40 to 60, one point of headroom under the
lowest (maintainer's choice in session).

## Verification Strategy

- Local `scripts/coverage-services.sh` (all 20 services): lowest 61%, so `FAIL_UNDER=60` passes.
- actionlint passes. The job runs on the next PR that changes Python; if CI's numbers differ from the local run (for
  example, no Docker for the PostgreSQL-backed tests), it will show there.
