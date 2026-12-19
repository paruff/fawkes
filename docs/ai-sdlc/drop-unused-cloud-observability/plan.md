# Plan: delete the unused cloud observability configs (#2377)

Issue #2377 asked to pin the cloud observability agents (Fluent Bit 2.2.0, OTel contrib 0.92.0,
ADOT v0.40.0, X-Ray daemon 3.3.10) or delete the configs that are unused. Owner decision
(Slack, 2026-12-19): delete them, push once with the pre-push size hook skipped, and the owner
adds `large-pr-approved`.

## What is deleted

- `platform/observability/{aws,gcp,civo}/`: no Argo CD Application, ApplicationSet,
  kustomization, script, workflow or Terraform root references them. Only their own READMEs and
  the terratests below did. The CloudWatch module was already recorded as uncalled (#2850).
- `platform/observability/grafana/dashboards/{aws-costs,gcp-costs,civo-overview}.json`: only the
  deleted READMEs referenced them.
- `tests/terratest/gcp_observability_test.go`, and the parts of `aws_observability_test.go` that
  read the deleted files (CloudWatch plan, X-Ray DaemonSet, ADOT known gap). The EKS
  control-plane logging test and its 7-day retention known gap stay: they read `infra/aws/main.tf`.
- Inventory rows for these pins in `docs/ai-sdlc/version-currency/inventory.md` now say removed.

Older plans that mention these paths (`aws-observability-terratest`, `gcp-observability-terratest`,
`retire-fluentbit-otel-migration`, `opensearch-reference-cleanup`) are history and are left as is.

## Verification Strategy

- `grep -rn "platform/observability"` over YAML, shell, Terraform, Python, workflows and the
  Makefile finds nothing outside `docs/`, so nothing that deploys depends on the deleted paths.
- `go vet ./...` and `go test -run '^(TestAWSEKSControlPlaneLoggingValidation|TestAWSObservabilityKnownGapValidation)$'`
  in `tests/terratest` pass; `go mod tidy` moves `go.yaml.in/yaml/v3` to indirect.
- Unit tests and pre-commit hooks pass.
- Not verified live: the issue's "verified on a real cluster" item does not apply to a deletion of
  configs no cluster runs.
