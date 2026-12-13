# remove-sample-apps — plan (#2393)

The three sample apps (`services/samples/`) deployed unpublished `latest` images
from `harbor.fawkes.local`, behind Argo CD apps parked in
`platform/apps-deferred/samples/`. Nothing deploys them. The owner decided on
2026-12-13 to delete them rather than publish and pin them (ADR-040).

One PR: delete `services/samples/`, `platform/apps-deferred/samples/` and the
unit test that only checked those two directories
(`tests/unit/test_sample_apps_manifests.py`). Remove the references that would
dangle: the three exceptions naming #2393, the inventory row, the Trivy skip
for the Java sample, the two smoke-script cases, the e2e catalog check and the
deferred-apps README line.

The PR is over 400 lines (about 4,300 outside the lock file), so it needs the
human `large-pr-approved` label.

## Verification Strategy

- `git grep -nE 'services/samples|sample-(java|nodejs|python)-app' -- . ':!docs/archive' ':!CHANGELOG.md' ':!docs/ai-sdlc'`
  finds nothing: no live reference is left.
- `pytest -q tests/unit/test_version_pins.py` passes. The guard fails on a
  stale exception, so a green run proves the three entries had to go.
- `pytest -q tests/unit` passes without the deleted test.
- `scripts/smoke-service-image.sh` still resolves every remaining service
  (the Service Images workflow runs it for each Dockerfile).
- `pre-commit run --files` on every touched file, plus the push hooks.
