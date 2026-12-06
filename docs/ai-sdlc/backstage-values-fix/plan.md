# Plan: Backstage Helm values move where the chart reads them

Fixes #2726 (found by the Backstage slice of #2698, see `docs/ai-sdlc/backstage-tests/plan.md`).

Eleven values sat at the top level of the Application's Helm values, where chart 2.11.0 ignores them. They now
sit under `backstage:` with the chart's names (`replicas`, `containerSecurityContext`, `pdb.create`), the probes
use Backstage's real endpoints, and a techdocs `emptyDir` is mounted at `/app/techdocs`. The app-config
ConfigMap volume is dropped: nothing deploys `backstage-app-config`, so mounting it would hang the pod.

Follow-up (separate PR, keeps this one under the 400-line gate): delete or reconcile
`platform/apps/backstage/values.yaml` and its README references.

## Verification Strategy

- Static: `tests/unit/test_backstage_values.py` 14 pass, 1 xfail (the standalone `values.yaml` marker, which stays
  until the follow-up). Four strict `xfail` markers removed: they pass.
- Render: `helm template` of the Application's values on chart 2.11.0 shows 2 replicas, a PodDisruptionBudget,
  limits, the `/.backstage/health/v1/*` probes, seccomp and the techdocs mount.
- Live (after Argo CD syncs): `tests/smoke/test_backstage.py` passes with its marker removed; watch for OOM
  or crash loops, since limits apply for the first time.
