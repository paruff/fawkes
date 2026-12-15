# Plan: Argo Rollouts chart 2.43.1 to 2.44.0 (v1.10.0 to v1.11.0)

Traces to AC-BETA-06 (no high or critical finding in a deployed image), goal #3054 and #3119, epic #1805. The owner
approved this bump on 2026-12-15. Scanned with Trivy (HIGH+CRITICAL, linux/amd64): `argo-rollouts:v1.10.0` has 16
findings, `v1.11.0` has 1, none critical.

Chart 2.44.0 (published 2026-12-12) is the first with v1.11.0. It is 3 days old and a minor release, so inside
ADR-040's 7-day wait: an exception on the owner's approval. This edits an existing ArgoCD `Application`
(`targetRevision` only), which the owner approved on 2026-12-15.

`helm template` of both chart versions renders the same 14 objects (kinds and names identical); the only
rendered difference in images is `quay.io/argoproj/argo-rollouts:v1.10.0` to `v1.11.0`. The chart also ships CRDs;
v1.11.0 may change them, and the golden paths' canary Rollouts (python, java, beta-check) depend on them.

## Verification Strategy

- `tests/unit/test_argo_rollouts_version.py` expects chart 2.44.0. Written red first (it saw 2.43.1), now green
  with the pin guard.
- Before sync: read the Argo CD diff, especially any CRD change.
- After sync: both controller replicas Ready on v1.11.0; the three Rollouts (`python-fawkes-path`, `java-fawkes-path`,
  `beta-check-fawkes-path`) stay Healthy; `tests/smoke/test_platform_services.py::test_no_rollout_is_degraded` passes; a
  `golden-path-verification` run completes a canary. Any Rollout going Degraded: revert this PR.
