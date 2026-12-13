# Plan: gate Release Please on the AKS verification run (#2954)

AKS proves Alpha and Beta (owner decision). `release-gate-lan` ran on k3s-lan and failed every night
from 2026-12-07, so the 0.3.166 release PR (#2482) merged and no tag was cut. `golden-path-verification`
already runs on AKS every night, so Release Please now gates on it.

- The gate job in `.github/workflows/release-please.yml` reads one variable, `GATE_WORKFLOW`, and nothing
  else names the gating workflow. When AKS is retired, change that value.
- The gate stays strict: no release PR or tag on a missing, red or older-than-36-hours run.
- `release-gate-lan` keeps running as a signal and no longer blocks a release.
- Blocked by #2953 (two scheduled `golden-path-verification` runs in a row pass): the gate is only as
  useful as that workflow is trustworthy. The 2026-12-12 scheduled run passed.

## Verification Strategy

```bash
.venv/bin/python -m pytest tests/unit/test_release_please_gate.py
actionlint .github/workflows/release-please.yml
test "$(grep -c 'golden-path-verification.yml' .github/workflows/release-please.yml)" -eq 1
! grep -q 'release-gate-lan' .github/workflows/release-please.yml
```

- Red first: with the old workflow, 4 of 8 tests failed (the name appears 0 times and `release-gate-lan`
  still blocks) before the edit.
- After: 8 pass. Four of them run the gate step's shell against a stubbed `gh` and show it passes only on
  a fresh green run, failing on no run, a red run and a 40-hour-old green run. Loosening the age limit
  or the success check made the matching case fail, so the tests do bite.
- After merge: the first Release Please run on `main` completes with `success`, and `v0.3.166` or later
  is tagged (`gh release view v0.3.166`). Not yet observed.
