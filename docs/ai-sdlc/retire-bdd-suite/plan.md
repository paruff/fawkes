# Plan: retire tests/bdd (KL-19, final removal)

paruff/fawkes#2714, the last slice of #2697. Every feature in `tests/bdd/` now has a replacement, merged in the earlier
slices (#2698–#2713): repo checks in `tests/unit/`, cluster checks in `tests/smoke/`, service behaviour next to each
service, Terratest and Jest where those fit. Kept product Gherkin is indexed in `tests/acceptance/README.md`.

Done in three PRs so the reviewable parts stay small:

1. #2893: scripts and make targets run or check the replacement tests; `make test-bdd` removed.
2. #2894: docs, READMEs and instructions name the replacements; the `python-bdd-acceptance` job and the
   `tests/bdd/**` trigger removed (maintainer approved).
3. This PR (needs `large-pr-approved`, merge after 1 and 2): deletes `tests/bdd/`, drops `behave` from
   `requirements-dev.txt` (`pytest-bdd` stays for the kept Gherkin; the golden-path template and sample app keep their
   own `behave`), removes the KL-05 and KL-19 entries from `docs/KNOWN_LIMITATIONS.md`, and drops Bandit's `tests/bdd`
   exclude in `code-quality.yml` with the directory (maintainer-approved workflow change).

Left as history: `docs/archive/`, `docs/ai-sdlc/`, the changelog, the audit notes, and the "Replaces tests/bdd/..."
docstrings of the replacement tests.

## Verification Strategy

- `pytest tests/unit`: `693 passed, 20 skipped, 28 xfailed` without `tests/bdd`.
- `bats tests/bats/unit/test_check_ai_readiness.bats`: 15 ok after the readiness script's new default and count fix
  (its `find ... || true | wc -l` counted nothing); the real run now reports Gherkin for discovery-metrics, feedback and
  feedback-bot.
- `bash -n` on every edited script; actionlint on both workflows.
- `grep -rn "pytest_bdd\|behave"` finds only the kept Gherkin runners and the golden-path template's generated project.
