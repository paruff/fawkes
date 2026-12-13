# Plan: remove the trivial BDD features

KL-19, paruff/fawkes#2707. Three one-scenario features, each handled on its own:

- `simple.feature`: checked only that pytest-bdd was wired (`assert True`). Dropped; it tests nothing in Fawkes,
  and pytest-bdd itself is removed in #2714.
- `infrastructure_provisioning.feature`: "provision EKS with `ignite.sh`". The `When` and `Then` steps had empty
  bodies, and the remaining steps needed AWS credentials, so it never ran in CI. Dropped. AWS provisioning checks
  belong to the Terratest slice (#2708).
- `crashloop-notification.feature`: real read-only cluster checks (#1808). Moved to `tests/smoke/test_prometheus_stack.py`
  (`make test-live`): a `KubePodCrashLooping` PrometheusRule is loaded, and Alertmanager can read the chat webhook file.
  The webhook Secret is optional and supplied by a person, so the second test skips, with its reason, when the Secret
  does not exist instead of failing.

## Verification Strategy

- On `fawkes-dev-aks` and `k3s-lan`: rule test passes; webhook test skips (Secret not created on either cluster).
- Red: with `NS` set to `argocd`, the rule test fails. With the guard pointed at a Secret that exists, the webhook test
  reaches `kubectl exec` and fails because the file is missing. Both restored.
- `ruff`, `mypy --ignore-missing-imports tests/smoke/` clean.
