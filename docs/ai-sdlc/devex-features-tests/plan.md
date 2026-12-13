# Plan: experimentation and space-metrics BDD features become service and manifest tests

KL-19, paruff/fawkes#2706 (part 1 of 2; accessibility-testing and devex-dashboard follow). Both features' steps were
repo greps: they checked that strings such as `/api/v1/friction/log` appeared in `main.py`.

- experimentation.feature (18 scenarios): the behaviour scenarios are already service tests (#2673). New
  `tests/unit/test_experimentation_manifests.py` covers the deployment ones: `DATABASE_URL` is the stored
  `experiment_user` login, the config names the shared cluster's `experiment` database, probes and the ServiceMonitor
  hit routes the app serves, selectors match, limits, and a PDB that still lets a node drain.
- space-metrics.feature (12 scenarios): new `services/space-metrics/tests/test_api_contract.py` runs the API on SQLite:
  `/health` names the service, all five dimensions with the fields clients read, logged friction is counted, pulse
  answers are accepted and validated, the health score is bounded with a status, Prometheus metrics are declared.
  Privacy (the response threshold) was already covered by the service's tests.

Found, not fixed: experimentation commits its admin token in plain text (strict `xfail`, paruff/fawkes#2844).

Not ported: Unleash and Plausible integration (configured URLs the code never reads), pod restarts and resource usage
on a cluster (experimentation is deferred). The feature and step files are deleted with #2714: each step file binds its
feature, and deleting the pair exceeds the PR-size gate.

## Verification Strategy

- experimentation manifests: 6 pass, 1 xfail. Changing the secret key, DB name, metrics path and PDB each failed one
  test; restored.
- space-metrics service: 45 pass. Changing the service name, the friction count, the score status and the pulse bound
  each failed one test; restored.
