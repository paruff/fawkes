# Plan: sign golden-path images where Kyverno can read the signature

## Problem

The admission plane's policy report on AKS (2026-12-21) flagged the live python golden-path pod:
`unverified image ghcr.io/paruff/python-fawkes-path:4b153b5 ... .attestors[0].entries[0].keys: no signatures found`.
The same night the security plane's `cosign verify` accepted that image with the same key.

GHCR shows why. The image (digest `sha256:52bee034...`) has no `.sig` tag. Its signatures are two
`application/vnd.dev.sigstore.bundle.v0.3+json` manifests under the fallback tag `sha256-52bee034...`. That is
cosign 3's default bundle format, which `cosign sign` in the pipeline (cosign v3.1.6) writes. Kyverno's keys
attestor in `verify-golden-path-images` reads the legacy `.sig` tag. A public report against the same Kyverno
release (chart 3.9.2, Kyverno 1.19.2) found the same error for bundle-format images and found that an image
signed with `--new-bundle-format=false` was admitted with the same key.

## Change

`platform/apps/tekton/golden-path-pipeline.yaml`: the `sign` step adds `--new-bundle-format=false`. The
`attest` step is unchanged, because the policy checks only the signature. The comment says to remove the
flag once the Kyverno in use reads cosign bundles.

Images signed before this change keep only bundle signatures, so they stay flagged until each golden path
builds again.

## Verification Strategy

- Unit: `tests/unit/test_pipeline_signs_and_sboms.py` asserts the flag on the sign step (fails without it).
- Live: after the next golden-path build, the GHCR repository has a `sha256-<digest>.sig` tag for the new
  image. The policy report in staging has no `fail` result for that pod. The security plane's
  `cosign verify --key` still passes.
- Not verified here: no cluster or registry write access from this session, so the flag's effect is taken
  from cosign's documented behaviour and the public report, not a local run.
