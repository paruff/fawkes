# Plan: wire the chaos Schedule into Argo CD

Traces to epic #1805, checklist item "A chaos experiment runs against staging without a human manually triggering each
step" (the epic body; not an AC-BETA criterion). The owner approved wiring the Schedule on 2026-12-16 (merged as #3167,
approval for this Application given in the same session).

A new Argo CD Application, `chaos-mesh-experiments`, syncs only `platform/apps/chaos-mesh/schedules/` into the
`chaos-mesh` namespace, so the daily pod-kill Schedule runs with nobody applying it. The Schedule file moves from
`experiments/` (one-shot, manual) to `schedules/`. The ApplicationSet that generates platform Applications reads one
`source`, and nothing in the repo uses `sources`, so the Helm chart Application is left alone and this is a separate
path-based Application, listed in `platform/bootstrap/path-based-applications.yaml` like `grafana-dashboards`.

The bootstrap ApplicationSet is applied by hand and does not self-heal (KL-14). The live `path-based-applications` is
already behind `main` (the `fawkesRevision` change); applying the whole file also ships that. The owner decides how to
apply it (or to apply the new Application directly) after this merges.

## Verification Strategy

- `tests/unit/test_chaos_pod_kill_schedule.py` went red first (no Application, not listed) and is green: the
  Application syncs only the `schedules` directory into `chaos-mesh`, with automated sync, no `CreateNamespace`, a
  positive sync wave; the directory holds only the Schedule; the file is listed in the ApplicationSet.
- `kubectl apply --dry-run=server` on AKS accepts the Application and creates nothing.
- After the apply: Argo CD shows `chaos-mesh-experiments` Synced and Healthy,
  `kubectl get schedule -n chaos-mesh` lists the Schedule, and the day after the first 06:00 UTC run a `PodChaos`
  appears in `chaos-mesh`, a `staging` pod is replaced, and the nightly verification stays green.
