# Plan: security-plane BDD scenarios become pytest wiring checks

KL-19 slice 3. The four `security-plane-*.feature` files (sbom, signing, scanning, policies; 34 scenarios) ran
through `security_plane_steps.py` (706 lines). About two thirds of its steps had empty bodies ("the deployment
should be blocked", "fixed versions should be suggested"), so those scenarios passed whatever the repo held.

Change: `tests/unit/test_security_plane_wiring.py` keeps only checks that can fail: SBOM workflow formats, 90-day
retention and validation; keyless Cosign signing and SBOM attestation; every caller of the shared scan pinned by
SHA with the gate inputs stated, each scan kind run somewhere, blocking on CRITICAL, SARIF upload, HIGH+CRITICAL
threshold; each policy file declares deny/violation rules. The old steps, features and the CI file-list entry go.

Not covered (and not claimed by the old suite either): that the Rego policies reject a root Deployment or
`:latest` tag, and that a signed image verifies. Both need `opa`/`conftest` or cosign run against fixtures;
tracked as a follow-up under KL-19 rather than faked here.

## Verification Strategy

- 21 tests pass. Mutating the real files (`retention-days: 90` to 30; `deny` renamed in the Dockerfile policy)
  made the matching tests fail; files restored.
- `python-bdd-acceptance` still runs quality_gates_steps.py; collection of the remaining step tree is unchanged.
