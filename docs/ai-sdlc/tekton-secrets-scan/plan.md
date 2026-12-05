# Plan: the golden-path pipeline scans for committed credentials

Found while porting the secrets-scanning BDD scenarios (KL-19, #2664): the in-cluster pipeline
`python-fawkes-path-pipeline` had no secrets scan. The old scenarios ("Pipeline Fails When Secrets Are
Detected") only asserted that the pipeline file exists. Scanning ran in pre-commit and in the GitHub CI
workflow, but an app built through Tekton could ship a committed credential into an image.

Change: a `secrets-scan` task (gitleaks v8.30.1, the version pre-commit uses) runs after `fetch-source`, beside
lint-and-test. `build-and-push` waits for it, so a finding stops the image being built. Output is redacted.
The clone is depth 1, so the task scans the working tree; full history stays with the shared GitHub scan.
An app's own `.gitleaks.toml` is honoured by gitleaks when present.

Not changed here: sealed-secret and allowlist policy, the GitHub workflows, and the pre-commit hooks.
Rollout is GitOps: ArgoCD syncs the Pipeline after merge, nothing is applied by hand.

Risk: the image is pulled from docker.io on first use; a rate limit would fail the task, not skip it.

## Verification Strategy

- `tests/unit/test_pipeline_scans_for_secrets.py`: 3 tests, red (`KeyError: 'secrets-scan'`) before the change,
  green after: task follows the clone and shares the workspace; `build-and-push` runs after it and the step
  cannot pass on a finding; image tag is pinned and output is redacted.
- The other 59 unit tests that read the pipeline still pass.
- The exact step command was run in `zricethezav/gitleaks:v8.30.1` against a planted token (exit 1, rule
  `github-pat`, file and line reported, value redacted) and against a clean tree (exit 0).
- Not verified in a cluster: a real PipelineRun. Check one after ArgoCD syncs.
