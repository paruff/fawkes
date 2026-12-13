# Plan: point scripts and make targets at the tests that replaced tests/bdd (KL-19)

Part of paruff/fawkes#2714. Before `tests/bdd/` is deleted, nothing that runs may depend on it:

- `tests/acceptance/run-test.sh`: each `pytest tests/bdd -k ...` block runs the replacement (security plane, quality
  gates and secrets wiring; DataHub manifests; AI observability dashboard; multi-channel feedback; Argo CD smoke tests).
  Harbor, data quality and VSM have no repository-level replacement, so the script says so instead of running nothing.
- `scripts/validate-at-*.sh` and `validate-nasa-tlx.py` check the kept feature files at their new paths (or, for
  accessibility and the AI dashboard, the Jest and pytest files that replaced them).
- `scripts/check-ai-readiness.sh` counts Gherkin under `services/<name>/` by default (the bats fixture still overrides
  `TESTS_BDD_DIR`), and its count now works: `find ... || true | wc -l` piped only `true` into `wc`.
- `make test-bdd` is removed; `dev-loop` and `vibe-start` use `make test-live`. `infra/local-dev/validate.sh` runs the
  smoke tests instead of `behave`.

## Verification Strategy

- `bash -n` on every edited script; `bats tests/bats/unit/test_check_ai_readiness.bats`: 15 ok.
- `scripts/check-ai-readiness.sh --dry-run` now reports Gherkin for discovery-metrics, feedback and feedback-bot.
