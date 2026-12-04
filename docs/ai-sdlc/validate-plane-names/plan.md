# Plan: name acceptance scripts for their plane; provider-agnostic registry check

Traces to paruff/fawkes#2636. `validate-at-e1-NNN` says nothing about what is
tested, so scripts and make targets are named `validate-plane-<plane>` (cluster,
gitops, portal, devsecops, observability, registry, platform-e2e). AT-E1 ids stay
in script headers and report JSON. The registry plane no longer assumes Harbor:
it checks the OCI v2 API, login, push and pull-back digest for Harbor, GHCR,
ECR, ACR, GCR/GAR, GitLab or any registry; the old Harbor checks live on as
`validate-plane-registry-harbor`, run when the provider is Harbor.

## Verification Strategy

- Every `make validate-plane-*` target resolves and runs (no "No rule" error).
- `REGISTRY=ghcr.io/paruff make validate-plane-registry` (verified): API, login,
  push and pull digest all pass; digest compared against the registry, not local state.
- `make validate-plane-platform-e2e` finds each plane through the new names.
- `shellcheck` and `shfmt` via pre-commit; no remaining reference to the old
  script names outside docs/archive.
- No test removed: the Harbor checks are kept verbatim in the Harbor script.
