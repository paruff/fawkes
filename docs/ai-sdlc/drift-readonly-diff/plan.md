# Plan: Detect Bootstrap Drift without write verbs

Traces to #3156. `scripts/detect-drift.sh` ran `kubectl diff -k platform/bootstrap`, which sends a dry-run apply and so needs
`create` and `patch`. The account the workflow logs in as (`golden-path-verifier`) is read-only on purpose
(`docs/runbooks/golden-path-verifier/read-rbac.yaml`), so every run failed with `cannot create resource "appprojects"`.

## Approach

Compare in the script instead of asking the API server to:

1. `kubectl kustomize platform/bootstrap` renders what Git wants.
2. `kubectl create --dry-run=client -o json` turns it into JSON. Client-side only; it never sends the objects.
3. `kubectl get -f - -o json` fetches the live copy of each rendered object. Needs only `get`, which the verifier has
   (checked 2026-12-16: 6 of 8 objects found, 2 reported NotFound).
4. `scripts/detect-drift.jq` reports an object that is missing live, and any field Git sets that live does not match.
   Fields only the server sets (status, uid, resourceVersion, managedFields, defaulted fields) are not in the rendered
   object, so they cannot be reported. Live extras are not drift.

Exit codes stay: 0 no drift, 1 drift, 2 error. A `get` failure other than NotFound (for example Forbidden) is exit 2.

No RBAC change, no workflow change. `read-rbac.yaml` keeps its wording except one comment that said `kubectl diff` needed
the AppProject and ApplicationSet reads.

## Verification Strategy

- `tests/unit/test_detect_drift.py`, written red first (the filter does not exist, and the script still calls `kubectl diff`):
  the filter reports a missing object, a differing field and a differing list item, and ignores server-only fields and live
  extras; the script, run against a fake `kubectl`, exits 0, 1 and 2 as above and never calls `diff`, `apply` or a
  non-client `create`.
- The fake `kubectl` records every call, so the test fails if a write verb comes back.
- Real cluster, as the verifier (`kubectl --as=system:serviceaccount:fawkes:golden-path-verifier`): run the script and
  expect exit 1 naming `golden-paths-staging` and `golden-paths-prod` as missing, and no `Forbidden`.
- After merge: `Detect Bootstrap Drift` on `main` ends in exit 0 or 1, never 2.
