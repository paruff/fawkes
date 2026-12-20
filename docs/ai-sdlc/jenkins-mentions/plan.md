# Plan: remove the last Jenkins mentions outside docs (#3088)

Owner decision (2026-12-13): `scripts/`, `tests/`, `infra/` and `platform/` don't mention Jenkins; its history lives in
`docs/` and the ADRs. Eight files still did: an InSpec README section with a Jenkinsfile stage, an example
ExternalSecret name, the Tekton README's first line, and five "Jenkins retired" comments. Each now says what the code
does today (Tekton, ADR-036). The example ExternalSecret now names one that exists,
`platform/apps/external-secrets/externalsecret-argocd-admin.yaml`.

Not changed: `tests/unit/test_retired_manifests.py` and `tests/unit/test_templates_no_legacy_refs.py`, which name
Jenkins on purpose to keep it gone.

## Verification Strategy

- Before: `git grep -il jenkins -- scripts tests infra platform env.example` listed 10 files. After: only the two guard
  tests.
- Comment and Markdown changes only: `pre-commit run --files` on the touched files, and the unit suite.
