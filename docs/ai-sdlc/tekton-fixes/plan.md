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
