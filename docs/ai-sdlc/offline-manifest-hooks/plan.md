# Plan: manifest hooks that run with the network off (#2762)

`kubeval` (kubeconform) downloaded JSON schemas on every run, and `argocd-validate` pulls every chart, so both need
the network (#2730 moved them to pre-push). Owner decision (2026-12-10): a pinned cache outside the repo, hooks stay at
pre-push. Split by hook, as the issue's size note suggests: this first PR covers `kubeval`; `argocd-validate` follows.

## kubeval (this PR)

`scripts/kubeconform-offline.sh FILE...` lists the schema each resource needs (from kubeconform's own JSON output),
downloads any the cache lacks from `yannh/kubernetes-json-schema`, records a 404 (a CRD) as `<file>.missing`, then runs
`kubeconform -strict -ignore-missing-schemas` against the cache alone. The cache is
`${FAWKES_SCHEMA_CACHE:-${XDG_CACHE_HOME:-$HOME/.cache}/fawkes/kubeconform-schemas}/v<version>-standalone-strict/`,
keyed by the Kubernetes version pinned in `infra/azure/variables.tf` (1.37.1), so the schemas match the cluster. Before,
the hook used the unversioned `master` schemas. The hook still checks the same files. CI runs the same hook, so it fills
its own cache on its first run; no workflow change.

## Verification Strategy

- `tests/unit/test_kubeconform_offline.py`, with every proxy pointed at a closed port: red before (5 failed, no script),
  green after (5 passed). It covers a valid manifest from the cache, an invalid one still failing, a CRD recorded as
  missing being skipped, an unfilled cache failing with the schema's name, and the hook calling the script.
- Real run: with an empty cache, `pre-commit run kubeval --hook-stage pre-push --all-files` passed and cached 50
  entries (25 schemas, 25 CRDs marked missing) in about 8 s. Then with HTTPS and HTTP proxies at a closed port, the
  same command passed. Adding an unknown field to `platform/apps/backstage/platform-endpoints.yaml` made the offline run
  fail on it; file restored.
- The old hook (master schemas) also passes on `main`, so pinning 1.37.1 rejects nothing new.
- Not done here: the issue's `docker run --network none` form; the closed-port proxy is the stand-in.
