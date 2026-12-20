# Plan: chaos experiments target staging

Traces to epic #1805, acceptance criterion "A chaos experiment runs against staging without a human manually
triggering each step" (cited from the epic body; no AC-BETA number is claimed). This is the first step only: it points
the two existing experiments at the namespace where the workload now runs. Automation is the next step.

The `fawkes` copy of `python-fawkes-path` was removed once staging and prod were verified, so an experiment selecting
`fawkes` matches no pods (`Selected=False`) and proves nothing. `python-fawkes-path-pod-kill.yaml` and
`python-fawkes-path-network-delay.yaml` now select namespace `staging`, and the runbook says so. Nothing is applied: the
experiments are not wired into any Argo CD Application and stay manual.

## Verification Strategy

- `tests/unit/test_chaos_experiments_target_staging.py` went red first (both experiments selected `fawkes`; the runbook
  still named it) and is green. `tests/unit/test_chaos_mesh_version.py` stays green.
- `kubectl get pods -n staging -l app=python-fawkes-path` returns the 2 pods the selector must match.
- Not yet shown: an experiment actually running. That needs a person to apply one (or the automation step), and is
  left for the owner's go-ahead because it injects a fault into a shared cluster.
