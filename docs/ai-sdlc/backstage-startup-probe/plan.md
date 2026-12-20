# Plan: restart Backstage when its backend fails to start

Found on 2026-12-20. A Backstage pod started while `db-shared-dev` was restarting (the CPU request change in #3295
restarted both). Its backend failed to connect to Postgres (ECONNREFUSED on 5432) and never finished starting, but the
Node process stayed up. The liveness probe kept passing, so Kubernetes never restarted the pod: it stayed 0/1 from
about 05:50Z until the owner deleted it at about 11:20Z, and `KubePodNotReady` and the rollout-stuck alert fired.

Why: the Application sets no `startupProbe`, so chart 2.11.0 uses its default, which checks
`/.backstage/health/v1/liveness`. That endpoint answers as soon as the HTTP server is up, even when the backend failed.
The owner approved drafting this fix on 2026-12-20.

Change: a `backstage.startupProbe` on `/.backstage/health/v1/readiness`, every 10s, failing after 30 tries. A pod that
is not ready within 5 minutes of starting is restarted, and liveness only takes over once start-up has succeeded.
Liveness and readiness stay as they are. One file in `platform/apps/backstage/` plus its test.

## Verification Strategy

- `tests/unit/test_backstage_values.py::test_startup_waits_for_readiness_and_restarts_a_backend_that_never_gets_ready`:
  red on main, green on this branch. The existing key-list test confirms `startupProbe` is a key chart 2.11.0 reads.
- After Argo CD syncs: `kubectl -n fawkes get deploy backstage -o jsonpath='{.spec.template.spec.containers[0].startupProbe}'`
  shows the readiness path, and both pods reach 1/1.
- Not tested live: a restart under a real Postgres outage. If Postgres stays down longer than 5 minutes the pod
  restarts until it comes back, which is the wanted behaviour.
