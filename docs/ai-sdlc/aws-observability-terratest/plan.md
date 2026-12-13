# Plan: aws-observability BDD feature moves to Terratest

KL-19, paruff/fawkes#2708. Maintainer decision: cloud-provider specs move to Terratest. `aws-observability.feature`
(26 scenarios) had steps that searched `.tf` files for words such as `log_group` or `retention`.

Change: `tests/terratest/aws_observability_test.go`, all `...Validation` tests, so `make terraform-test` and the
`terraform-tests.yml` CI job run them with no AWS account:

- `TestAWSCloudWatchObservabilityPlanValidation`: plans `platform/observability/aws/cloudwatch` with a fake account (a
  provider override in a temp copy) and checks the four dashboards, encrypted critical and warning SNS topics with an
  https Mattermost subscription, each of the eight alarms notifying the topic of its severity (from the plan's
  configuration references), and the log metric filters reading `/aws/eks/<cluster>/cluster`.
- `TestAWSEKSControlPlaneLoggingValidation`: parses `module "eks"` in `infra/aws/main.tf`: all five control-plane log
  types and a CloudWatch log group.
- `TestAWSXRayDaemonSetValidation`: the X-Ray DaemonSet uses its IRSA service account, has requests, limits and a
  liveness probe.
- `TestAWSObservabilityKnownGapValidation`: Go has no xfail, so each known gap is asserted as it is and fails once
  fixed (the strict-xfail equivalent): 7-day log retention against the documented 30, the CloudWatch module never
  called from `infra/aws`, and an ADOT config that fails `validate` with its pinned image. paruff/fawkes#2850.

`go.mod`: `hcl/v2` and `go.yaml.in/yaml/v3` move from indirect to direct (same versions).

Not ported: everything needing a live account (log groups, Logs Insights execution, X-Ray traces, ADOT export, cost
data, alarm notifications). They would need an opt-in integration test against a real EKS cluster; AWS is not the
active cloud. Logs Insights queries, cost dashboards and documentation scenarios only checked that words existed. The
feature and its 741-line step file are deleted with #2714 (size gate).

## Verification Strategy

- All four tests pass (plan takes about 16 s, offline).
- Red: an alarm sent to the wrong topic, an SNS topic without KMS, a missing log type, the X-Ray IRSA annotation
  renamed, and retention set to 30 (the gap test) each failed the matching test; restored.
- ADOT: `aws-otel-collector:v0.40.0 validate` on the committed config fails (`$1` escaping, unknown `jaeger` and
  `awscloudwatch` exporters), run in Docker.
