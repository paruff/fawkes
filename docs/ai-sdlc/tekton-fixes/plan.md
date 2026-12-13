# Plan: Fix Tekton Pipeline SonarQube Permissions and Add Trivy Visibility

## Context

- **KL-04**: SonarQube scanner failed with "AccessDeniedException: /workspace/source/.scannerwork" because prior tasks (fetch-source, lint-and-test) run as root and write the shared PVC workspace as root, but sonar-scanner-cli defaults to non-root UID.
- Previous workaround: `securityContext.runAsUser: 0` on sonar-scan task (privilege escalation).
- **KL-13**: Trivy scan uses `--ignore-unfixed` but provides no visibility into ignored CVEs.

## Changes

- `platform/apps/tekton/eventlistener-github-skeleton.yaml`: Add `fsGroup: 0` to both PipelineRun workspace PVCs (proper fix for SonarQube permissions)
- `platform/apps/tekton/golden-path-pipeline.yaml`:
  - Remove `securityContext.runAsUser: 0` workaround from sonar-scan task
  - Add `trivy-ignored-cves` step that outputs ignored CVEs as pipeline result (KL-13)

## Verification Strategy

- [ ] PipelineRun with sonar-scan task succeeds without `runAsUser: 0`
- [ ] Trivy scan produces `ignored-cves` result with JSON array of unfixed CVEs
- [ ] Pipeline passes without privilege escalation workaround
- [ ] Ignored CVEs visible in Tekton dashboard / pipeline results
- [ ] No functional changes to pipeline behavior - only fixes and visibility

## Acceptance Criteria

- PipelineRun succeeds on both python and java templates
- `kubectl get taskrun -n fawkes -l tekton.dev/pipelineRun=<run>` shows sonar-scan succeeded
- Trivy ignored CVEs result appears in pipeline results
- `pre-commit run --all-files` passes
- `make test-unit` passes

## Follow-up 2026-12-08: the fsGroup fix never applied

The first Verification Strategy item failed. A PVC spec has no `fsGroup` field (it is a pod
`securityContext` field), so the API server dropped it. Every PipelineRun since #2617 merged on
2026-12-04 has failed at sonar-scan with the same `AccessDeniedException`. Found while proving
criterion 1 of #1805: run `gate-check-python-fawkes-path-c5df4` stopped at sonar-scan, so it
never reached the Trivy gate.

## Follow-up changes

- `golden-path-pipeline.yaml`: sonar-scan passes `-Dsonar.working.directory=/tmp/.scannerwork`. The
  scanner writes only there and reads the source, so it needs no root and no fsGroup.
- `eventlistener-github-skeleton.yaml`: remove the dropped `fsGroup: 0` lines.
- `tests/unit/test_sonar_scan_can_write.py`: pins both.

## Follow-up Verification Strategy

- [x] `tests/unit/test_sonar_scan_can_write.py` failed before the change and passes after it
- [ ] After Argo CD syncs the merge, a PipelineRun for `python-fawkes-path` passes sonar-scan
- [ ] A run of branch `gate-check/known-vulnerable-dep` (PyJWT 1.7.1, CVE-2022-29217) fails at
      scan-image, and gitops-promote does not run (#1805 criterion 1)
