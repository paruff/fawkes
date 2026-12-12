# pin-service-images — plan (#2393)

Three small PRs replace floating image tags with the published versions named in
the issue, and remove the matching rows from `tests/unit/version-pin`
exceptions so the guard would catch a regression.

## Verification Strategy

Per PR, before and after:

1. `! grep -rnE 'image: .*:latest' services/nps/k8s services/ai-code-review/k8s
   services/anomaly-detection/k8s templates/golden-path-service` — fails until
   PR 3 lands, then must pass.
2. `uv run --no-project --python 3.13 --with pytest --with pyyaml python -m
   pytest -q tests/unit/test_version_pins.py` — the guard fails on a stale
   exceptions entry as well as on a new violation, so each PR's row removal is
   proven by the test going green while the remaining rows stay.
3. `pre-commit run --files <files>` for each PR's file set, plus the full
   pre-push suite (it caught the ADR-041 amd64 nodeSelector on the
   anomaly-detection deployment once its image became a ghcr.io/paruff one).

Tags come from the issue (published on ghcr.io, pullable without a login,
checked 2026-12-11): nps `5ee62e6`, ai-code-review `094f544`,
anomaly-detection `7da32cd`; the template pins `my-service:0.1.0` and the
nginx example comment gets `1.29.0`. The sample-app exceptions stay: their
images are not published, so the issue stays open for them.
