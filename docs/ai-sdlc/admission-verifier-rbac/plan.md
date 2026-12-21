# Plan: the admission plane tells a missing permission from a missing policy

## Problem

The nightly Golden Path Verification of 2026-12-21 failed on all three golden paths. The new admission plane
(`scripts/validate-golden-path-admission.sh`, #3291) said `ClusterPolicy verify-golden-path-images not found`.
The run logs in as the verifier account, whose ClusterRole (`docs/runbooks/golden-path-verifier/read-rbac.yaml`)
has no rule for `kyverno.io/clusterpolicies` or `wgpolicyk8s.io/policyreports`. The script sent kubectl's
error to /dev/null, so a refused read read as a missing policy. The same night the AKS smoke tests found every
Argo CD application healthy apart from openbao-secrets, so the policy's own application is not the cause.

Two smaller faults in the same script:
- A refused PolicyReport list prints an empty list and exits 1; the script then appended a fallback list, gave
  jq two documents and hit `syntax error in expression (error token is "0")` on line 139.
- With no permission to read reports, the report check passed with "no failed results".

## Change

- `read-rbac.yaml`: get/list on `kyverno.io/clusterpolicies` and `wgpolicyk8s.io/policyreports`.
- New `admission-probe-rbac.yaml`: a Role in staging with create on pods, for the server-side dry-run probe.
  RBAC cannot limit create to dry runs, so this is a real write; it is optional and applied by hand.
- The script records a refused read or probe as a failure that names the file to apply, never as a
  missing policy or a pass, and reads each report into one JSON document.

Both RBAC files are applied by hand, as before; nothing here is synced by Argo CD.

## Verification Strategy

- Unit: `tests/unit/test_validate_golden_path_admission.py` with a stub kubectl. New cases: forbidden policy read,
  forbidden probe, forbidden report list (empty list plus exit 1). The three new cases fail on the old script.
- Live: after the owner applies `read-rbac.yaml` (and, if wanted, `admission-probe-rbac.yaml`), dispatch
  Golden Path Verification and expect the admission plane to report the policy's mode instead of "not found".
