# Plan: focalboard BDD feature becomes manifest checks

KL-19, paruff/fawkes#2700. `focalboard-deployment.feature` (7 scenarios) described a running Focalboard: HTTP 200, data
surviving a redeploy, SSO, kanban actions, a default template and Grafana metrics. Focalboard is in
`platform/apps-deferred`, so none of it could run; the steps checked that words like "postgres" or "limits:" appeared.

Change: `tests/unit/test_focalboard_manifests.py` parses the manifests the kustomization lists and checks: pinned image,
app container requests and limits, hardened containers, boards stored in the shared cluster's `focalboard` database as
`focalboard_user` with TLS required (and that database exists), the password from the `store-secrets.sh` login, uploaded
files on the PVC, probes, Service selector and named ports, Ingress host matching `serverRoot`, and the metrics listener.

Found, not fixed (strict `xfail`s, paruff/fawkes#2826): the PVC pins a `standard` class AKS lacks, the init container
has no limits, and nothing scrapes the metrics (annotations only, no ServiceMonitor).

Not ported: SSO (standalone Focalboard supports only `native` auth, so the claim cannot hold without a different
product), the default board template and columns (runtime data), Grafana dashboards (none exist). HTTP 200, persistence
across a redeploy and board actions belong in `make test-live` once Focalboard is activated.

## Verification Strategy

- 12 pass, 3 xfail. Mutating DB host, secret key, files mount, Ingress host, Service selector, metrics address and
  image tag (`latest`) each failed the matching test; restored.
