# Plan: take Chaos Mesh out of the default install

Traces to AC-BETA-06 (no known P0 security issues), issue #3117, epic #3228. The owner approved it on 2026-12-23.

## Why

- Chaos Mesh accounts for 20 of the 37 critical findings in third-party images (live scan, 2026-12-23). It already runs
  2.8.10, the newest release, so no update clears them.
- 12 of the 20 are false. CVE-2025-59359, -59360 and -59361 are in the controller's debug server, which 2.8.10 no longer
  contains (`pkg/ctrl` is gone from the v2.8.10 source). Trivy misreads the version the binaries report. The other 8
  are real findings in Debian packages and in `chaos-coredns`.
- `chaos-daemon` runs a privileged pod on every node.
- No 0.4 criterion needs it. Chaos drills are Goal 2, after Beta (`docs/ai-sdlc/client-scale-delivery/plan.md`).

## What changes

- The two default app lists in `platform/bootstrap/` no longer name Chaos Mesh or its daily schedule.
- Every manifest stays in `platform/apps/chaos-mesh/`, so a cluster that wants it can install it by hand.
- The smoke tests check Chaos Mesh only where it is installed.
- `docs/runbooks/chaos-testing.md` says how to install and remove it.

## What is lost

The daily pod kill in `staging`. It met "a chaos experiment runs against staging without a human" in the original scope
of #1805, which that epic now keeps as history. #1942 and #3036 need the add-on installed when they are taken up.

## Rollout

Merging changes nothing on a live cluster: `platform/bootstrap/` is applied by hand (KL-14), and the app lists never
delete an application (#2323). A person follows "Remove it" in the runbook.

## Verification Strategy

- `tests/unit/test_chaos_mesh_optional.py`, written red first: neither list names Chaos Mesh, both applications can be
  installed by hand, and the runbook removes the experiments before the controller.
- `tests/smoke/test_platform_workloads.py` passes on `fawkes-dev-aks` with Chaos Mesh installed, and skips its checks
  once it is removed.
- After the removal: no pod, webhook or CRD named `chaos` is left, and `scripts/aks-image-findings.sh --release-gate`
  no longer lists a `chaos-mesh` image.
