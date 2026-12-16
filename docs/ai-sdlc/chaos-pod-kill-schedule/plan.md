# Plan: a Chaos Mesh Schedule kills one staging pod every day

Traces to epic #1805, checklist item "A chaos experiment runs against staging without a human manually triggering each
step" (the epic body; this is not an AC-BETA criterion). The owner chose a Chaos Mesh `Schedule` over a workflow on
2026-12-16.

`python-fawkes-path-pod-kill-schedule.yaml` wraps the existing pod-kill in a `Schedule`: one pod of `python-fawkes-path`
in `staging`, daily at 06:00 UTC (three hours after the nightly verification), `concurrencyPolicy: Forbid`, five runs
of history. A 2-replica Rollout replaces the pod, so the service stays up. The file is not wired into any Argo CD
Application: wiring makes the fault fire on its own against a shared cluster, which needs the owner's approval.

## Verification Strategy

- `tests/unit/test_chaos_pod_kill_schedule.py` went red first (no file) and is green: kind and API version, five-field
  cron, pod-kill of one pod, selector `staging` and `app=python-fawkes-path`, no overlapping runs, bounded history.
- `kubectl apply --dry-run=server` against AKS accepts the manifest (the CRD requires `schedule` and `type`); nothing was
  created.
- After wiring, the evidence is the Schedule's history (`kubectl get podchaos -n chaos-mesh`), a replaced pod in
  `staging`, and a green `golden-path-verification` run the next night.
