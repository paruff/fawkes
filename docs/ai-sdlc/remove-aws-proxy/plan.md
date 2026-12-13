# remove-aws-proxy — plan (#2393)

`infra/aws/proxy-all.yaml` deploys `docker.com/paruff/fawkesproxy` with no tag.
The image is not published and nothing in workflows, the Makefile, scripts or
`infra/` references the manifest. Pinning an image that does not exist cannot be
verified, so the manifest is deleted rather than pinned (ADR-040). Owner
decision, 2026-12-13.

One PR: delete the manifest, drop its entry from
`tests/unit/version_pin_exceptions.yaml`, drop its row from
`docs/ai-sdlc/version-currency/inventory.md`.

The three sample apps under `services/samples/` are out of scope. Issue 2393
stays open for them until they are decided separately.

## Verification Strategy

- `git grep -nE 'proxy-all|fawkesproxy' -- .github Makefile scripts infra` finds
  nothing: no live consumer of the manifest.
- `pytest -q tests/unit/test_version_pins.py` passes. The guard fails on a stale
  exceptions entry, so a green run proves the entry had to go with the file.
- `pre-commit run --files` on every touched file, plus the push hooks.
