# Plan: Kyverno policies are tested with the Kyverno CLI, not BDD

KL-19. `kyverno-policies.feature` (10 scenarios) ran through `test_kyverno.py` (321 lines) in which every step set a
dictionary flag to `True` and then asserted it (`ctx["admission_denied"] = True; assert ctx["admission_denied"]`).
No policy was ever loaded. The suite could not fail.

The right tool is `kyverno test`, which evaluates the real policies in `platform/policies/` against fixture resources
with no cluster. `make test-policies` (also part of `make test-infra`) runs it in Docker with the CLI image matching
the deployed chart (chart 3.9.2 is Kyverno v1.19.2).

- `tests/kyverno/validate`: a compliant Pod passes and each bad one is denied: runAsNonRoot false, privileged,
  hostNetwork, a missing memory limit.
- `tests/kyverno/mutate`: platform labels added to a Deployment (and its pod template) without overwriting a label the
  owner set; ingress class defaults to nginx and an existing class is left alone; Vault annotations only on pods
  labelled `vault.fawkes.idp/inject: "true"`. Expected patched resources are written by hand from the policy intent.
- `tests/kyverno/generate`: a new Namespace triggers the default NetworkPolicy, ResourceQuota, LimitRange and
  ServiceAccount rules. This checks the rules fire; it does not diff the generated content.

Not covered: PolicyReport creation (an admission-controller behaviour, `make test-live`), generated-resource content,
the Audit-mode policies, and wiring into CI (a workflow edit that needs approval).

Noted, not changed: the Vault mutation writes `vault.hashicorp.com/*` annotations while the platform's secrets store
is OpenBao (ADR-037). Whether the OpenBao injector honours those annotations should be confirmed before relying on it.

## Verification Strategy

- `make test-policies`: 18 passed. Weakening the real policies (default ingress class, runAsNonRoot value, memory
  limit rule, platform-label value) failed the matching tests in each suite; policies restored.
