# Plan: harden the public GitHub webhook

Follow-up to #2417 and #2419. TLS stays with #2437.

## Approach

- The listener's account reads no Secrets, and an admission policy limits it to
  the TriggerTemplate's PipelineRun.
- The Ingress accepts only GitHub's addresses, with rate and body limits;
  ingress-nginx stops trusting `X-Forwarded-For`. The listener gets resource
  limits.
- Only the current tip of `main` is promoted.

## Verification Strategy

- `tests/unit/test_webhook_runs_golden_path.py`.
- Throwaway k3s with Tekton Triggers: the listener starts without Secret access,
  a signed push creates a PipelineRun, and other PipelineRuns from its account
  are denied.
- After merge, on AKS: a real push creates a PipelineRun (not 403), and a
  request from another address gets 403.
