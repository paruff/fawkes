# Plan: manifest hooks that run with the network off (#2762)

`kubeval` (kubeconform) downloaded JSON schemas on every run, and `argocd-validate` pulls every chart, so both need
the network (#2730 moved them to pre-push). Owner decision (2026-12-10): a pinned cache outside the repo, hooks stay at
pre-push. Split by hook, as the issue's size note suggests: the first PR covered `kubeval`; the second covers `argocd-validate`.

## kubeval (first PR, merged)

`scripts/kubeconform-offline.sh FILE...` lists the schema each resource needs (from kubeconform's own JSON output),
downloads any the cache lacks from `yannh/kubernetes-json-schema`, records a 404 (a CRD) as `<file>.missing`, then runs
`kubeconform -strict -ignore-missing-schemas` against the cache alone. The cache is
`${FAWKES_SCHEMA_CACHE:-${XDG_CACHE_HOME:-$HOME/.cache}/fawkes/kubeconform-schemas}/v<version>-standalone-strict/`,
keyed by the Kubernetes version pinned in `infra/azure/variables.tf` (1.37.1), so the schemas match the cluster. Before,
the hook used the unversioned `master` schemas. The hook still checks the same files. CI runs the same hook, so it fills
its own cache on its first run; no workflow change.

## argocd-validate (second PR)

`scripts/render-all-applications.sh` no longer runs `helm repo add`. For each chart Application it pulls the chart at
its pinned `targetRevision` with `helm pull` (`--repo` for an HTTP repo, the full `oci://` reference otherwise) into
`${FAWKES_CHART_CACHE:-${XDG_CACHE_HOME:-$HOME/.cache}/fawkes/charts}/<sha256(repoURL)[:12]>/<chart>-<version>.tgz`,
once, and renders that tarball with the Application's values. A cached tarball is used as is, with no network call.
Every chart Application pins an exact version (15 checked on 2026-12-21), so the issue's stop rule does not apply. CI
starts with an empty cache, so it still pulls from the real chart sources. Path Applications are unchanged.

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
- argocd-validate: `tests/unit/test_argocd_render_offline.py` runs the script in a copy of the repo layout with a
  stand-in `helm` that fails every pull while offline and renders only a local tarball: red before (5 failed), green
  after (5 passed). It covers a chart pulled once into the cache, the render passing offline from the cache with no
  pull, the Application's values being passed, an OCI chart pulled by its full reference, and an uncached chart failing
  offline with its name and version.
- `tests/unit/test_render_all_applications.py` keeps its assertions; its stand-in `helm` now answers `helm pull` with a
  tarball, and the test points `FAWKES_CHART_CACHE` at its temp directory so it never touches the user's cache.
- Not verified here: a real chart. This machine's network blocks every chart host the Applications use (14 hosts, and
  Docker Hub rate-limits the OCI one), so the real script renders the 12 path Applications and fails all 15 charts,
  online and offline alike. The owner runs `pre-commit run argocd-validate --hook-stage pre-push --all-files` once
  online, then once with the network off, to confirm.
